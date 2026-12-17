/* =============================================================================
   028 - Completing a purchase order moves its stock into inventory
   -----------------------------------------------------------------------------
   Re-creates sp_Orders_UpdateStatus only. No table / view / index change.

   Behaviour added on top of the current procedure:
     - Setting status = 'completed' on a 'purchase' order receives every
       order_items line into dbo.inventory exactly once:
          * MERGE on (store_id, product_id, expiry_date): an existing lot with
            the same shelf life is summed, otherwise a new lot is created.
          * The shelf life used is today + 30 days, matching the default of
            sp_Inventory_ReceiveFromOrder when the file has no expiry_date.
          * One inventory_transactions row per line is written with
            transaction_type = 'import', reference_type = 'order' and
            reference_id = the order id, so the movement can be traced.
     - Orders imported from Excel/CSV already received their stock when they
       were created (reference_type = 'import_excel'). If any import
       transaction already exists for the order, the block is skipped, so the
       stock is never added twice.

   Everything runs inside the procedure's single transaction: either the
   status change and the stock movement both commit, or neither does.
   ============================================================================= */

SET QUOTED_IDENTIFIER ON;
SET ANSI_NULLS ON;
GO

CREATE OR ALTER PROCEDURE dbo.sp_Orders_UpdateStatus
    @OrderId BIGINT,
    @Status  VARCHAR(20),
    @UserId  INT = NULL
AS
BEGIN
    SET NOCOUNT ON;
    DECLARE @Today DATE = CAST(SYSDATETIME() AS DATE);
    DECLARE @CurrentStatus VARCHAR(20);
    DECLARE @OrderType VARCHAR(20);
    DECLARE @StoreId INT;

    BEGIN TRY
        IF @@TRANCOUNT = 0 BEGIN TRANSACTION;

        SELECT @CurrentStatus = status,
               @OrderType     = order_type,
               @StoreId       = store_id
        FROM dbo.orders
        WHERE order_id = @OrderId;

        IF @CurrentStatus IS NULL
            THROW 50001, N'Order not found', 1;

        IF @Status NOT IN ('pending', 'completed', 'cancelled')
            THROW 50005, N'Status is not valid', 1;

        IF @UserId IS NOT NULL AND NOT EXISTS (SELECT 1 FROM dbo.users WHERE user_id = @UserId)
            THROW 50005, N'user_id does not exist', 1;

        /* pending -> pending/completed/cancelled; cancelled -> cancelled/pending;
           completed -> completed only. */
        IF NOT (
            (@CurrentStatus = 'pending'   AND @Status IN ('pending', 'completed', 'cancelled')) OR
            (@CurrentStatus = 'cancelled' AND @Status IN ('cancelled', 'pending')) OR
            (@CurrentStatus = 'completed' AND @Status = 'completed')
        )
            THROW 50004, N'Status transition is not allowed', 1;

        UPDATE dbo.orders
        SET status     = @Status,
            updated_at = SYSDATETIME()
        WHERE order_id = @OrderId;

        /* Receive the purchase lines the first time the order is completed.
           Imported orders already wrote import transactions at creation. */
        IF @Status = 'completed'
           AND @OrderType = 'purchase'
           AND @CurrentStatus <> 'completed'
           AND NOT EXISTS (
               SELECT 1
               FROM dbo.inventory_transactions
               WHERE reference_id = @OrderId
                 AND transaction_type = 'import')
        BEGIN
            IF NOT EXISTS (SELECT 1 FROM dbo.order_items WHERE order_id = @OrderId)
                THROW 50005, N'Purchase order has no items to receive', 1;

            ;WITH src AS (
                SELECT oi.product_id,
                       DATEADD(DAY, 30, @Today) AS expiry_date,
                       oi.quantity,
                       oi.unit_cost
                FROM dbo.order_items oi
                WHERE oi.order_id = @OrderId
            )
            MERGE dbo.inventory AS t
            USING (
                SELECT product_id, expiry_date, SUM(quantity) AS add_qty
                FROM src
                GROUP BY product_id, expiry_date
            ) AS s
            ON t.store_id = @StoreId
               AND t.product_id = s.product_id
               AND t.expiry_date = s.expiry_date
            WHEN MATCHED THEN
                UPDATE SET t.quantity      = t.quantity + s.add_qty,
                           t.received_date = @Today,
                           t.updated_at    = SYSDATETIME()
            WHEN NOT MATCHED THEN
                INSERT (store_id, product_id, expiry_date, quantity, received_date)
                VALUES (@StoreId, s.product_id, s.expiry_date, s.add_qty, @Today);

            INSERT INTO dbo.inventory_transactions (
                store_id, product_id, expiry_date, transaction_type, quantity,
                unit_cost, reference_type, reference_id, transaction_date,
                user_id, note
            )
            SELECT @StoreId,
                   oi.product_id,
                   DATEADD(DAY, 30, @Today),
                   'import',
                   oi.quantity,
                   oi.unit_cost,
                   'order',
                   @OrderId,
                   SYSDATETIME(),
                   @UserId,
                   N'Complete purchase order'
            FROM dbo.order_items oi
            WHERE oi.order_id = @OrderId;
        END

        IF @@TRANCOUNT > 0 COMMIT TRANSACTION;
        EXEC dbo.sp_Orders_Get @OrderId = @OrderId;
    END TRY
    BEGIN CATCH
        IF @@TRANCOUNT > 0 ROLLBACK TRANSACTION;
        IF ERROR_NUMBER() IN (2601, 2627)
            THROW 50002, N'Duplicate inventory transaction', 1;
        THROW;
    END CATCH
END;
GO
