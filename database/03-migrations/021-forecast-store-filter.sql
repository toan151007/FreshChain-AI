/* =========================================================================
   021 - STORE FILTER FOR FORECASTS (SQL Server)

   Chay file nay SAU database/03-migrations/020-store-filters.sql.

   Muc tieu: cho phep trang Du bao loc theo mot cua hang.
   KHONG doi cau truc bang, KHONG them cot, KHONG them procedure.

   Chi mot procedure phai viet lai:
     sp_Forecasts_Seasonal   + @StoreId

   Hai procedure con lai da nhan @StoreId tu truoc, file nay chi ghi chu lai
   de nguoi doc khong di tim them:
     sp_Forecasts_Latest     @StoreId co tu migration 014
     sp_Reports_TopSelling   @StoreId co tu migration 020

   Quy uoc: @StoreId = NULL => tat ca cua hang (giu nguyen hanh vi cu).
   Khi loc theo cua hang, chi so mua vu duoc tinh LAI trong pham vi cua hang
   do (ty trong san pham / ty trong cua hang), khong lay chi so toan chuoi.
   Nho vay "nen nhap / nen tranh" phan anh dung cua hang dang xem.

   File giu ASCII (comment tieng Anh) de chay duoc tren Windows PowerShell.

   Chay: sqlcmd -S "LAPTOP-I39E3UT2\SQLEXPRESS" -U sa -P <mat_khau> -C \
                 -d spoilage_predictor -I -b -i database\03-migrations\021-forecast-store-filter.sql
   ========================================================================= */

SET QUOTED_IDENTIFIER ON;
SET ANSI_NULLS ON;
GO


/* -------------------------------------------------------------------------
   sp_Forecasts_Seasonal

   Them @StoreId vao cuoi danh sach tham so (tham so co default phai nam
   cuoi). Filter chi dat o buoc dung #tagged - moi bang tam ben duoi deu duoc
   tinh tu #tagged nen chi so mua vu, hang trong mua va so ngay mau tu dong
   thu hep theo cua hang.
   ------------------------------------------------------------------------- */

CREATE OR ALTER PROCEDURE dbo.sp_Forecasts_Seasonal
    @Season  VARCHAR(10) = NULL,
    @StoreId INT         = NULL
AS
BEGIN
    SET NOCOUNT ON;
    BEGIN TRY
        IF @@TRANCOUNT = 0 BEGIN TRANSACTION;

        IF OBJECT_ID(N'tempdb..#tagged') IS NOT NULL DROP TABLE #tagged;

        CREATE TABLE #tagged (
            product_id  INT           NOT NULL,
            sale_date   DATE          NOT NULL,
            qty         DECIMAL(18,3) NOT NULL,
            season_code VARCHAR(10)   NOT NULL
        );

        INSERT INTO #tagged (product_id, sale_date, qty, season_code)
        SELECT
            oi.product_id,
            CAST(o.order_date AS DATE) AS sale_date,
            SUM(oi.quantity) AS qty,
            CASE
                WHEN MONTH(o.order_date) IN (2, 3, 4) THEN 'spring'
                WHEN MONTH(o.order_date) IN (5, 6, 7) THEN 'summer'
                WHEN MONTH(o.order_date) IN (8, 9, 10) THEN 'autumn'
                ELSE 'winter'
            END AS season_code
        FROM dbo.order_items oi
        JOIN dbo.orders o ON o.order_id = oi.order_id
        WHERE o.status = 'completed'
          AND o.order_type = 'sale'
          AND (@StoreId IS NULL OR o.store_id = @StoreId)
        GROUP BY
            oi.product_id,
            CAST(o.order_date AS DATE),
            CASE
                WHEN MONTH(o.order_date) IN (2, 3, 4) THEN 'spring'
                WHEN MONTH(o.order_date) IN (5, 6, 7) THEN 'summer'
                WHEN MONTH(o.order_date) IN (8, 9, 10) THEN 'autumn'
                ELSE 'winter'
            END;

        IF NOT EXISTS (SELECT 1 FROM #tagged)
        BEGIN
            IF @@TRANCOUNT > 0 COMMIT TRANSACTION;
            RETURN;
        END

        SELECT season_code, COUNT(DISTINCT sale_date) AS days
        INTO #season_days
        FROM #tagged
        GROUP BY season_code;

        SELECT COUNT(DISTINCT sale_date) AS days,
               MIN(sale_date) AS date_from,
               MAX(sale_date) AS date_to
        INTO #overall
        FROM #tagged;

        SELECT product_id, SUM(qty) AS total_qty
        INTO #product_total
        FROM #tagged
        GROUP BY product_id;

        SELECT product_id, season_code, SUM(qty) AS total_qty
        INTO #product_season
        FROM #tagged
        GROUP BY product_id, season_code;

        SELECT season_code, SUM(qty) AS total_qty
        INTO #season_total
        FROM #tagged
        GROUP BY season_code;

        SELECT SUM(qty) AS total_qty
        INTO #grand_total
        FROM #tagged;

        SELECT
            x.product_id,
            x.product_code,
            x.product_name,
            x.unit,
            x.category_name,
            x.season_code,
            x.season_order,
            x.avg_daily_qty,
            x.overall_daily_qty,
            x.sample_days,
            x.season_share,
            x.seasonal_index,
            x.rank_in_season,
            x.season_products,
            CASE
                WHEN x.rank_in_season <= x.import_cut THEN 'import'
                WHEN x.rank_in_season > x.season_products - x.import_cut THEN 'avoid'
                ELSE 'neutral'
            END AS recommendation,
            x.data_from,
            x.data_to
        FROM (
            SELECT
                ps.product_id,
                p.product_code,
                p.product_name,
                p.unit,
                cat.category_name,
                ps.season_code,
                CASE ps.season_code
                    WHEN 'spring' THEN 1
                    WHEN 'summer' THEN 2
                    WHEN 'autumn' THEN 3
                    ELSE 4
                END AS season_order,
                CAST(ps.total_qty / NULLIF(sd.days, 0) AS DECIMAL(18,3)) AS avg_daily_qty,
                CAST(pt.total_qty / NULLIF(o.days, 0) AS DECIMAL(18,3)) AS overall_daily_qty,
                sd.days AS sample_days,
                CAST(ps.total_qty / NULLIF(pt.total_qty, 0) AS DECIMAL(12,6)) AS season_share,
                CAST(
                    (ps.total_qty / NULLIF(pt.total_qty, 0))
                    / NULLIF(st.total_qty / NULLIF(g.total_qty, 0), 0)
                    AS DECIMAL(10,4)
                ) AS seasonal_index,
                ROW_NUMBER() OVER (
                    PARTITION BY ps.season_code
                    ORDER BY
                        (ps.total_qty / NULLIF(pt.total_qty, 0))
                        / NULLIF(st.total_qty / NULLIF(g.total_qty, 0), 0) DESC,
                        p.product_name
                ) AS rank_in_season,
                COUNT(*) OVER (PARTITION BY ps.season_code) AS season_products,
                CAST(CEILING(COUNT(*) OVER (PARTITION BY ps.season_code) * 0.2) AS INT)
                    AS import_cut,
                CONVERT(VARCHAR(10), o.date_from, 23) AS data_from,
                CONVERT(VARCHAR(10), o.date_to, 23) AS data_to
            FROM #product_season ps
            JOIN #season_days sd ON sd.season_code = ps.season_code
            JOIN #product_total pt ON pt.product_id = ps.product_id
            JOIN #season_total st ON st.season_code = ps.season_code
            CROSS JOIN #grand_total g
            CROSS JOIN #overall o
            JOIN dbo.products p ON p.product_id = ps.product_id
            JOIN dbo.categories cat ON cat.category_id = p.category_id
        ) x
        WHERE (@Season IS NULL OR x.season_code = @Season)
        ORDER BY x.season_order, x.seasonal_index DESC, x.product_name;

        DROP TABLE #tagged;
        DROP TABLE #season_days;
        DROP TABLE #overall;
        DROP TABLE #product_total;
        DROP TABLE #product_season;
        DROP TABLE #season_total;
        DROP TABLE #grand_total;

        IF @@TRANCOUNT > 0 COMMIT TRANSACTION;
    END TRY
    BEGIN CATCH
        IF @@TRANCOUNT > 0 ROLLBACK TRANSACTION;
        THROW;
    END CATCH
END;
GO

PRINT N'021-forecast-store-filter.sql applied.';
GO
