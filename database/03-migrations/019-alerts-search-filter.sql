/* =========================================================================
   019 - ALERTS: SEARCH BY PRODUCT NAME / STORE NAME
   -------------------------------------------------------------------------
   Adds the optional @Search parameter to sp_Alerts_List so the Alerts page
   can filter by product name or store name.

   - The alerts table is NOT changed: no column, no index, no constraint.
   - @Search is trimmed and an empty string is treated as NULL, so an empty
     search box behaves exactly like no search at all.
   - COLLATE Latin1_General_CI_AI makes the comparison accent-insensitive and
     case-insensitive: "sua", "Sua" and "Sua" (with diacritics) all match
     "Sua chua 500g". Do NOT use Vietnamese_CI_AI here: that collation sorts
     u and u-with-horn as two different letters, so "nuoc" would not match
     "Nuoc loc 500ml" (verified on SQL Server 2025).
   - @StoreId already existed; it is kept as the store filter used by the
     new dropdown, so only the search parameter is new.

   Run:
     sqlcmd -S "<host>" -U sa -P <password> -C -d spoilage_predictor -I -b ^
            -i database\03-migrations\019-alerts-search-filter.sql

   Safe to run more than once (CREATE OR ALTER).
   ========================================================================= */

SET QUOTED_IDENTIFIER ON;
SET ANSI_NULLS ON;
GO

CREATE OR ALTER PROCEDURE dbo.sp_Alerts_List
    @StoreId    INT = NULL,
    @ProductId  INT = NULL,
    @AlertType  VARCHAR(30) = NULL,
    @Severity   VARCHAR(10) = NULL,
    @IsRead     BIT = NULL,
    @IsResolved BIT = NULL,
    @Page       INT = 1,
    @PageSize   INT = 20,
    @Search     NVARCHAR(200) = NULL
AS
BEGIN
    SET NOCOUNT ON;
    IF @Page < 1 SET @Page = 1;
    IF @PageSize < 1 SET @PageSize = 20;
    IF @PageSize > 100 SET @PageSize = 100;
    SET @Search = NULLIF(LTRIM(RTRIM(@Search)), N'');
    DECLARE @Offset INT = (@Page - 1) * @PageSize;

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
               OR s.store_name   COLLATE Latin1_General_CI_AI LIKE N'%' + @Search + N'%');

        SELECT a.alert_id, a.store_id, a.product_id, a.alert_type, a.severity,
               a.title, a.message, a.expiry_date, a.current_stock,
               a.threshold_value, a.is_read, a.is_resolved, a.created_at,
               a.resolved_at,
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
        ORDER BY a.created_at DESC, a.alert_id
        OFFSET @Offset ROWS FETCH NEXT @PageSize ROWS ONLY;

        IF @@TRANCOUNT > 0 COMMIT TRANSACTION;
    END TRY
    BEGIN CATCH
        IF @@TRANCOUNT > 0 ROLLBACK TRANSACTION;
        THROW;
    END CATCH
END;
GO
