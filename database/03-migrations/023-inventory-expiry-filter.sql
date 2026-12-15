/* =============================================================================
   023 - Inventory expiry filters
   -----------------------------------------------------------------------------
   Adds @ExpiryAfter DATE = NULL to sp_Inventory_List so the Kho hang screen can
   ask for a range instead of only an upper bound:

     expired  : expiry_date <  today              (ExpiryBefore = today - 1)
     expiring : today <= expiry_date <= today + N (ExpiryAfter = today)
     fresh    : expiry_date >  today + N          (ExpiryAfter = today + N + 1)

   No table / view / index changes: only one procedure is re-created, so the
   file is safe to run more than once. @ExpiryAfter is appended LAST so every
   existing positional EXEC keeps its meaning (all callers use named params
   anyway).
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
    @ExpiryAfter  DATE = NULL
AS
BEGIN
    SET NOCOUNT ON;
    IF @Page < 1 SET @Page = 1;
    IF @PageSize < 1 SET @PageSize = 20;
    IF @PageSize > 100 SET @PageSize = 100;
    DECLARE @Offset INT = (@Page - 1) * @PageSize;

    BEGIN TRY
        IF @@TRANCOUNT = 0 BEGIN TRANSACTION;

        SELECT COUNT(*) AS total
        FROM dbo.inventory i
        WHERE (@StoreId IS NULL OR i.store_id = @StoreId)
          AND (@ProductId IS NULL OR i.product_id = @ProductId)
          AND (@ExpiryDate IS NULL OR i.expiry_date = @ExpiryDate)
          AND (@ExpiryBefore IS NULL OR i.expiry_date <= @ExpiryBefore)
          AND (@ExpiryAfter IS NULL OR i.expiry_date >= @ExpiryAfter)
          AND (@InStockOnly = 0 OR i.quantity > 0);

        SELECT i.inventory_id, i.store_id, i.product_id, i.expiry_date,
               i.quantity, i.received_date, i.batch_code,
               i.created_at, i.updated_at,
               DATEDIFF(DAY, CAST(SYSDATETIME() AS DATE), i.expiry_date) AS days_to_expiry,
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
          AND (@InStockOnly = 0 OR i.quantity > 0)
        ORDER BY i.inventory_id
        OFFSET @Offset ROWS FETCH NEXT @PageSize ROWS ONLY;

        IF @@TRANCOUNT > 0 COMMIT TRANSACTION;
    END TRY
    BEGIN CATCH
        IF @@TRANCOUNT > 0 ROLLBACK TRANSACTION;
        THROW;
    END CATCH
END;
GO
