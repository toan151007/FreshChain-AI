/* =============================================================================
   024 - Inventory / Alerts expiry split + stock receive from purchase import
   -----------------------------------------------------------------------------
   1. sp_Inventory_List
        - New @FreshOnly BIT = 0 (appended LAST) so the Kho hang screen can ask
          for healthy lots only: expiry_date > today + 30 days.
        - ORDER BY expiry_date ASC (nearest expiry first, NULL expiry last).
        - No table / view / index changes.

   2. sp_Alerts_List
        - New @ExpiryStatus VARCHAR(10) = NULL  ('expiring' | 'expired')
        - New @ExpiryDays   INT          = NULL
        - Returns days_left = DATEDIFF(DAY, today, expiry_date).
            expiring : today <= expiry_date <= today + @ExpiryDays
                       ordered by days_left ASC (0, 1, 2, 3 ...)
            expired  : expiry_date < today AND overdue days > @ExpiryDays
                       ordered by overdue days ASC (1, 2, 3 ...)
        - COUNT and SELECT share the exact same filters.
        - No table / view / index changes.

   3. sp_Inventory_ReceiveFromOrder
        - Receives the lines of an imported purchase order into dbo.inventory:
          merges stock into an existing (store, product, expiry_date) lot or
          inserts a new lot, then writes one inventory_transactions row per
          line (transaction_type = 'import', reference_type = 'import_excel').
        - Uses TRY/CATCH + TRANSACTION. No schema change.

   4. sp_Alerts_SyncExpiry
        - Creates missing unresolved expiry alerts for EVERY live lot expiring
          within @WarningDays (default 30) or already expired, so the Canh bao
          screen can show all near-expiry / expired lots.
        - Keeps current_stock / severity / alert_type in sync with inventory.
        - Only touches expiry alerts (never creates over_stock noise).

   5. Backfill: EXEC dbo.sp_Alerts_SyncExpiry @WarningDays = 30
        Safe to run more than once.
   ============================================================================= */

SET QUOTED_IDENTIFIER ON;
SET ANSI_NULLS ON;
GO

CREATE OR ALTER PROCEDURE dbo.sp_Inventory_List
    @StoreId      INT  = NULL,
    @ProductId    INT  = NULL,
    @ExpiryDate   DATE = NULL,
    @ExpiryBefore DATE = NULL,
    @InStockOnly  BIT  = 0,
    @Page         INT  = 1,
    @PageSize     INT  = 20,
    @ExpiryAfter  DATE = NULL,
    @FreshOnly    BIT  = 0
AS
BEGIN
    SET NOCOUNT ON;
    IF @Page < 1 SET @Page = 1;
    IF @PageSize < 1 SET @PageSize = 20;
    IF @PageSize > 100 SET @PageSize = 100;
    DECLARE @Offset INT = (@Page - 1) * @PageSize;
    DECLARE @Today  DATE = CAST(SYSDATETIME() AS DATE);

    BEGIN TRY
        IF @@TRANCOUNT = 0 BEGIN TRANSACTION;

        SELECT COUNT(*) AS total
        FROM dbo.inventory i
        WHERE (@StoreId IS NULL OR i.store_id = @StoreId)
          AND (@ProductId IS NULL OR i.product_id = @ProductId)
          AND (@ExpiryDate IS NULL OR i.expiry_date = @ExpiryDate)
          AND (@ExpiryBefore IS NULL OR i.expiry_date <= @ExpiryBefore)
          AND (@ExpiryAfter IS NULL OR i.expiry_date >= @ExpiryAfter)
          AND (@FreshOnly = 0 OR (i.expiry_date IS NOT NULL AND i.expiry_date > DATEADD(DAY, 30, @Today)))
          AND (@InStockOnly = 0 OR i.quantity > 0);

        SELECT i.inventory_id, i.store_id, i.product_id, i.expiry_date,
               i.quantity, i.received_date, i.batch_code,
               i.created_at, i.updated_at,
               DATEDIFF(DAY, @Today, i.expiry_date) AS days_to_expiry,
               s.store_code, s.store_name,
               p.product_code, p.product_name
        FROM dbo.inventory i
        JOIN dbo.stores s ON s.store_id = i.store_id
        JOIN dbo.products p ON p.product_id = i.product_id
        WHERE (@StoreId IS NULL OR i.store_id = @StoreId)
          AND (@ProductId IS NULL OR i.product_id = @ProductId)
          AND (@ExpiryDate IS NULL OR i.expiry_date = @ExpiryDate)
          AND (@ExpiryBefore IS NULL OR i.expiry_date <= @ExpiryBefore)
          AND (@ExpiryAfter IS NULL OR i.expiry_date >= @ExpiryAfter)
          AND (@FreshOnly = 0 OR (i.expiry_date IS NOT NULL AND i.expiry_date > DATEADD(DAY, 30, @Today)))
          AND (@InStockOnly = 0 OR i.quantity > 0)
        ORDER BY CASE WHEN i.expiry_date IS NULL THEN 1 ELSE 0 END,
                 i.expiry_date ASC,
                 i.inventory_id ASC
        OFFSET @Offset ROWS FETCH NEXT @PageSize ROWS ONLY;

        IF @@TRANCOUNT > 0 COMMIT TRANSACTION;
    END TRY
    BEGIN CATCH
        IF @@TRANCOUNT > 0 ROLLBACK TRANSACTION;
        THROW;
    END CATCH
END;
GO

CREATE OR ALTER PROCEDURE dbo.sp_Alerts_List
    @StoreId      INT = NULL,
    @ProductId    INT = NULL,
    @AlertType    VARCHAR(30) = NULL,
    @Severity     VARCHAR(10) = NULL,
    @IsRead       BIT = NULL,
    @IsResolved   BIT = NULL,
    @Page         INT = 1,
    @PageSize     INT = 20,
    @Search       NVARCHAR(200) = NULL,
    @ExpiryStatus VARCHAR(10) = NULL,
    @ExpiryDays   INT = NULL
AS
BEGIN
    SET NOCOUNT ON;
    IF @Page < 1 SET @Page = 1;
    IF @PageSize < 1 SET @PageSize = 20;
    IF @PageSize > 100 SET @PageSize = 100;
    SET @Search = NULLIF(LTRIM(RTRIM(@Search)), N'');
    DECLARE @Offset INT = (@Page - 1) * @PageSize;
    DECLARE @Today  DATE = CAST(SYSDATETIME() AS DATE);

    IF @ExpiryStatus IS NOT NULL AND @ExpiryStatus NOT IN ('expiring', 'expired')
        SET @ExpiryStatus = NULL;
    IF @ExpiryDays IS NULL
        SET @ExpiryDays = CASE WHEN @ExpiryStatus = 'expired' THEN 0 ELSE 30 END;
    IF @ExpiryDays < 0 SET @ExpiryDays = 0;

    BEGIN TRY
        IF @@TRANCOUNT = 0 BEGIN TRANSACTION;

        /* The search needs stores/products, so the count query joins them too.
           Without the join the total would ignore the search and the page
           counter would show pages that are always empty. */
        SELECT COUNT(*) AS total
        FROM dbo.alerts a
        LEFT JOIN dbo.stores s ON s.store_id = a.store_id
        LEFT JOIN dbo.products p ON p.product_id = a.product_id
        WHERE (@StoreId IS NULL OR a.store_id = @StoreId)
          AND (@ProductId IS NULL OR a.product_id = @ProductId)
          AND (@AlertType IS NULL OR a.alert_type = @AlertType)
          AND (@Severity IS NULL OR a.severity = @Severity)
          AND (@IsRead IS NULL OR a.is_read = @IsRead)
          AND (@IsResolved IS NULL OR a.is_resolved = @IsResolved)
          AND (@Search IS NULL
               OR p.product_name COLLATE Latin1_General_CI_AI LIKE N'%' + @Search + N'%'
               OR s.store_name   COLLATE Latin1_General_CI_AI LIKE N'%' + @Search + N'%')
          AND (@ExpiryStatus IS NULL OR (
                a.alert_type IN ('expiring_soon', 'expired')
                AND a.expiry_date IS NOT NULL
                AND (
                    (@ExpiryStatus = 'expiring'
                     AND a.expiry_date >= @Today
                     AND a.expiry_date <= DATEADD(DAY, @ExpiryDays, @Today))
                    OR
                    (@ExpiryStatus = 'expired'
                     AND a.expiry_date < @Today
                     AND DATEDIFF(DAY, a.expiry_date, @Today) > @ExpiryDays)
                )
          ));

        SELECT a.alert_id, a.store_id, a.product_id, a.alert_type, a.severity,
               a.title, a.message, a.expiry_date,
               DATEDIFF(DAY, @Today, a.expiry_date) AS days_left,
               a.current_stock, a.threshold_value, a.is_read, a.is_resolved,
               a.created_at, a.resolved_at,
               s.store_code, s.store_name,
               p.product_code, p.product_name
        FROM dbo.alerts a
        LEFT JOIN dbo.stores s ON s.store_id = a.store_id
        LEFT JOIN dbo.products p ON p.product_id = a.product_id
        WHERE (@StoreId IS NULL OR a.store_id = @StoreId)
          AND (@ProductId IS NULL OR a.product_id = @ProductId)
          AND (@AlertType IS NULL OR a.alert_type = @AlertType)
          AND (@Severity IS NULL OR a.severity = @Severity)
          AND (@IsRead IS NULL OR a.is_read = @IsRead)
          AND (@IsResolved IS NULL OR a.is_resolved = @IsResolved)
          AND (@Search IS NULL
               OR p.product_name COLLATE Latin1_General_CI_AI LIKE N'%' + @Search + N'%'
               OR s.store_name   COLLATE Latin1_General_CI_AI LIKE N'%' + @Search + N'%')
          AND (@ExpiryStatus IS NULL OR (
                a.alert_type IN ('expiring_soon', 'expired')
                AND a.expiry_date IS NOT NULL
                AND (
                    (@ExpiryStatus = 'expiring'
                     AND a.expiry_date >= @Today
                     AND a.expiry_date <= DATEADD(DAY, @ExpiryDays, @Today))
                    OR
                    (@ExpiryStatus = 'expired'
                     AND a.expiry_date < @Today
                     AND DATEDIFF(DAY, a.expiry_date, @Today) > @ExpiryDays)
                )
          ))
        ORDER BY CASE WHEN @ExpiryStatus = 'expiring' THEN a.expiry_date END ASC,
                 CASE WHEN @ExpiryStatus = 'expired'  THEN a.expiry_date END DESC,
                 a.created_at DESC,
                 a.alert_id ASC
        OFFSET @Offset ROWS FETCH NEXT @PageSize ROWS ONLY;

        IF @@TRANCOUNT > 0 COMMIT TRANSACTION;
    END TRY
    BEGIN CATCH
        IF @@TRANCOUNT > 0 ROLLBACK TRANSACTION;
        THROW;
    END CATCH
END;
GO

CREATE OR ALTER PROCEDURE dbo.sp_Inventory_ReceiveFromOrder
    @OrderId       BIGINT,
    @StoreId       INT,
    @UserId        INT = NULL,
    @ReferenceType VARCHAR(30) = 'import_excel',
    @ItemsJson     NVARCHAR(MAX)
AS
BEGIN
    SET NOCOUNT ON;
    DECLARE @Today DATE = CAST(SYSDATETIME() AS DATE);

    BEGIN TRY
        IF @@TRANCOUNT = 0 BEGIN TRANSACTION;

        IF NOT EXISTS (SELECT 1 FROM dbo.orders WHERE order_id = @OrderId)
            THROW 50005, N'order_id does not exist', 1;
        IF NOT EXISTS (SELECT 1 FROM dbo.stores WHERE store_id = @StoreId)
            THROW 50005, N'store_id does not exist', 1;
        IF @UserId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.users WHERE user_id = @UserId)
            THROW 50005, N'user_id does not exist', 1;
        IF @ReferenceType NOT IN ('import_excel', 'order', 'manual', 'transfer')
            THROW 50005, N'reference_type is not valid', 1;
        IF @ItemsJson IS NULL OR NOT EXISTS (SELECT 1 FROM OPENJSON(@ItemsJson))
            THROW 50005, N'items must contain at least one line', 1;

        IF EXISTS (
            SELECT 1
            FROM OPENJSON(@ItemsJson) WITH (product_id INT '$.product_id') j
            LEFT JOIN dbo.products p ON p.product_id = j.product_id
            WHERE p.product_id IS NULL)
            THROW 50005, N'Unknown product_id in items', 1;
        IF EXISTS (
            SELECT 1
            FROM OPENJSON(@ItemsJson) WITH (quantity DECIMAL(15,3) '$.quantity') j
            WHERE j.quantity IS NULL OR j.quantity <= 0)
            THROW 50005, N'quantity must be greater than zero', 1;

        ;WITH src AS (
            SELECT j.product_id,
                   ISNULL(j.expiry_date, DATEADD(DAY, 30, @Today)) AS expiry_date,
                   j.quantity,
                   j.unit_cost,
                   LEFT(j.batch_code, 50) AS batch_code
            FROM OPENJSON(@ItemsJson) WITH (
                product_id  INT            '$.product_id',
                quantity    DECIMAL(15,3)  '$.quantity',
                expiry_date DATE           '$.expiry_date',
                unit_cost   DECIMAL(15,2)  '$.unit_cost',
                batch_code  NVARCHAR(50)   '$.batch_code'
            ) j
        )
        MERGE dbo.inventory AS t
        USING (
            SELECT product_id, expiry_date,
                   SUM(quantity) AS add_qty,
                   MAX(batch_code) AS batch_code
            FROM src
            GROUP BY product_id, expiry_date
        ) AS s
        ON t.store_id = @StoreId
           AND t.product_id = s.product_id
           AND t.expiry_date = s.expiry_date
        WHEN MATCHED THEN
            UPDATE SET t.quantity = t.quantity + s.add_qty,
                       t.received_date = @Today,
                       t.updated_at = SYSDATETIME(),
                       t.batch_code = COALESCE(t.batch_code, s.batch_code)
        WHEN NOT MATCHED THEN
            INSERT (store_id, product_id, expiry_date, quantity, received_date, batch_code)
            VALUES (@StoreId, s.product_id, s.expiry_date, s.add_qty, @Today, s.batch_code);

        ;WITH src AS (
            SELECT j.product_id,
                   ISNULL(j.expiry_date, DATEADD(DAY, 30, @Today)) AS expiry_date,
                   j.quantity,
                   j.unit_cost
            FROM OPENJSON(@ItemsJson) WITH (
                product_id  INT            '$.product_id',
                quantity    DECIMAL(15,3)  '$.quantity',
                expiry_date DATE           '$.expiry_date',
                unit_cost   DECIMAL(15,2)  '$.unit_cost'
            ) j
        )
        INSERT INTO dbo.inventory_transactions (
            store_id, product_id, expiry_date, transaction_type, quantity,
            unit_cost, reference_type, reference_id, transaction_date,
            user_id, note
        )
        SELECT @StoreId, src.product_id, src.expiry_date, 'import', src.quantity,
               src.unit_cost, @ReferenceType, @OrderId, SYSDATETIME(),
               @UserId, N'Import purchase order'
        FROM src;
        DECLARE @TxRows INT = @@ROWCOUNT;

        IF @@TRANCOUNT > 0 COMMIT TRANSACTION;

        SELECT @TxRows AS transaction_rows;
    END TRY
    BEGIN CATCH
        IF @@TRANCOUNT > 0 ROLLBACK TRANSACTION;
        IF ERROR_NUMBER() = 13609 THROW 50005, N'items is not valid JSON', 1;
        IF ERROR_NUMBER() IN (2601, 2627) THROW 50002, N'Duplicate inventory transaction', 1;
        THROW;
    END CATCH
END;
GO

CREATE OR ALTER PROCEDURE dbo.sp_Alerts_SyncExpiry
    @WarningDays INT = 30
AS
BEGIN
    SET NOCOUNT ON;
    IF @WarningDays < 0 SET @WarningDays = 0;
    DECLARE @Today    DATE = CAST(SYSDATETIME() AS DATE);
    DECLARE @Deadline DATE = DATEADD(DAY, @WarningDays, @Today);
    DECLARE @Created  INT = 0;
    DECLARE @Removed  INT = 0;

    BEGIN TRY
        IF @@TRANCOUNT = 0 BEGIN TRANSACTION;

        /* Drop unresolved expiry alerts whose lot no longer exists or is
           empty, so the Canh bao screen only lists real stock. */
        DELETE a
        FROM dbo.alerts a
        WHERE a.alert_type IN ('expiring_soon', 'expired')
          AND a.is_resolved = 0
          AND NOT EXISTS (
              SELECT 1
              FROM dbo.inventory i
              WHERE i.store_id = a.store_id
                AND i.product_id = a.product_id
                AND i.expiry_date = a.expiry_date
                AND i.quantity > 0
          );
        SET @Removed = @@ROWCOUNT;

        INSERT INTO dbo.alerts (
            store_id, product_id, alert_type, severity, title, message,
            expiry_date, current_stock
        )
        SELECT
            i.store_id,
            i.product_id,
            CASE WHEN i.expiry_date < @Today THEN 'expired' ELSE 'expiring_soon' END,
            CASE
                WHEN i.expiry_date < @Today THEN 'critical'
                WHEN i.expiry_date <= DATEADD(DAY, 1, @Today) THEN 'high'
                WHEN i.expiry_date <= @Deadline THEN 'medium'
                ELSE 'low'
            END,
            CASE WHEN i.expiry_date < @Today
                 THEN N'alert.title.EXPIRED'
                 ELSE N'alert.title.EXPIRING_SOON' END,
            NULL,
            i.expiry_date,
            i.quantity
        FROM dbo.inventory i
        WHERE i.quantity > 0
          AND i.expiry_date IS NOT NULL
          AND i.expiry_date <= @Deadline
          AND NOT EXISTS (
              SELECT 1 FROM dbo.alerts a
              WHERE a.product_id = i.product_id
                AND a.store_id = i.store_id
                AND a.expiry_date = i.expiry_date
                AND a.alert_type IN ('expiring_soon', 'expired')
                AND a.is_resolved = 0
          );
        SET @Created = @@ROWCOUNT;

        /* Keep unresolved expiry alerts aligned with current lot stock,
           severity and expired/expiring classification. */
        UPDATE a SET
            a.current_stock = i.quantity,
            a.alert_type = CASE WHEN i.expiry_date < @Today THEN 'expired' ELSE 'expiring_soon' END,
            a.severity = CASE
                WHEN i.expiry_date < @Today THEN 'critical'
                WHEN i.expiry_date <= DATEADD(DAY, 1, @Today) THEN 'high'
                WHEN i.expiry_date <= @Deadline THEN 'medium'
                ELSE 'low'
            END,
            a.title = CASE WHEN i.expiry_date < @Today
                           THEN N'alert.title.EXPIRED'
                           ELSE N'alert.title.EXPIRING_SOON' END
        FROM dbo.alerts a
        JOIN dbo.inventory i
          ON i.store_id = a.store_id
         AND i.product_id = a.product_id
         AND i.expiry_date = a.expiry_date
        WHERE a.alert_type IN ('expiring_soon', 'expired')
          AND a.is_resolved = 0
          AND i.quantity > 0
          AND i.expiry_date <= @Deadline;

        IF @@TRANCOUNT > 0 COMMIT TRANSACTION;

        SELECT @Created AS expiry_created, @Removed AS expiry_removed;
    END TRY
    BEGIN CATCH
        IF @@TRANCOUNT > 0 ROLLBACK TRANSACTION;
        THROW;
    END CATCH
END;
GO

EXEC dbo.sp_Alerts_SyncExpiry @WarningDays = 30;
GO
