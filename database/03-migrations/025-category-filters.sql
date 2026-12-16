/* =============================================================================
   025 - Category filter for inventory and alerts
   -----------------------------------------------------------------------------
   Cross-page navigation from the spoilage report sends product_id, store_id and
   category_id to /inventory and /alerts. Both lists already filtered by store
   and product; this migration appends @CategoryId so the filter can run in SQL
   instead of narrowing an already paginated page in Python.

   1. sp_Inventory_List  + @CategoryId INT = NULL
        Filters through dbo.products.category_id. The COUNT query now joins
        products too, so the total matches the page.
   2. sp_Alerts_List     + @CategoryId INT = NULL
        Same filter through dbo.products.category_id.

   Parameter is appended LAST (defaults must stay at the end). No table, view
   or index change.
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
    @FreshOnly    BIT  = 0,
    @CategoryId   INT  = NULL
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
        JOIN dbo.products p ON p.product_id = i.product_id
        WHERE (@StoreId IS NULL OR i.store_id = @StoreId)
          AND (@ProductId IS NULL OR i.product_id = @ProductId)
          AND (@CategoryId IS NULL OR p.category_id = @CategoryId)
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
          AND (@CategoryId IS NULL OR p.category_id = @CategoryId)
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
    @ExpiryDays   INT = NULL,
    @CategoryId   INT = NULL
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
          AND (@CategoryId IS NULL OR p.category_id = @CategoryId)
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
          AND (@CategoryId IS NULL OR p.category_id = @CategoryId)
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
