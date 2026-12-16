/* =============================================================================
   026 - Sort direction for the alerts list
   -----------------------------------------------------------------------------
   The Alerts page gets a sort toggle (ascending / descending by days left).
   Sorting has to happen in SQL so pagination stays correct across pages.

   1. sp_Alerts_List + @SortDir VARCHAR(4) = 'asc'
        asc  : expiry_date ASC  (smallest days_left first)
        desc : expiry_date DESC (largest days_left first)
        Rows without expiry_date (e.g. low_stock) always come last.
        Invalid/NULL values fall back to 'asc'.

   Parameter is appended LAST (defaults must stay at the end). No table, view
   or index change.
   ============================================================================= */

SET QUOTED_IDENTIFIER ON;
SET ANSI_NULLS ON;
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
    @CategoryId   INT = NULL,
    @SortDir      VARCHAR(4) = 'asc'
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
    IF @SortDir IS NULL OR LOWER(@SortDir) NOT IN ('asc', 'desc')
        SET @SortDir = 'asc';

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
        ORDER BY CASE WHEN a.expiry_date IS NULL THEN 1 ELSE 0 END,
                 CASE WHEN @SortDir = 'asc'  THEN a.expiry_date END ASC,
                 CASE WHEN @SortDir = 'desc' THEN a.expiry_date END DESC,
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
