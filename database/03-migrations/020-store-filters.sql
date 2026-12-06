/* =========================================================================
   020 - STORE FILTER FOR ANALYTICS (SQL Server)

   Chay file nay SAU database/03-migrations/019-alerts-search-filter.sql.

   Muc tieu: cho phep moi trang bao cao / phan tich loc theo mot cua hang.
   KHONG doi cau truc bang, KHONG them cot, KHONG them procedure.

   Ba procedure duoc CREATE OR ALTER lai:
     1. sp_Reports_TopSelling   + @StoreId
     2. sp_Dashboard_Overview   + @StoreId
     3. sp_Dashboard_Revenue    + @StoreId

   Quy uoc chung: @StoreId = NULL => tat ca cua hang (giu nguyen hanh vi cu).
   sp_Reports_SpoilageRisk / sp_Reports_SpoilageSummary da co @StoreId tu
   migration 015 nen khong phai sua.

   File giu ASCII (comment tieng Anh) de chay duoc tren Windows PowerShell.

   Chay: sqlcmd -S "LAPTOP-I39E3UT2\SQLEXPRESS" -U sa -P <mat_khau> -C \
                 -d spoilage_predictor -I -b -i database\03-migrations\020-store-filters.sql
   ========================================================================= */

SET QUOTED_IDENTIFIER ON;
SET ANSI_NULLS ON;
GO


/* -------------------------------------------------------------------------
   1. sp_Reports_TopSelling

   Them @StoreId. Khi loc theo cua hang, ngay mac dinh (khi @Date = NULL)
   cung phai lay theo cua hang do: cua hang co the khong ban duoc gi vao
   ngay ban hang toan he thong gan nhat, va khi do trang se trong vo ly.
   ------------------------------------------------------------------------- */

CREATE OR ALTER PROCEDURE dbo.sp_Reports_TopSelling
    @Date    DATE = NULL,
    @StoreId INT  = NULL
AS
BEGIN
    SET NOCOUNT ON;

    BEGIN TRY
        IF @@TRANCOUNT = 0
            BEGIN TRANSACTION;

        /* Fall back to the latest day with real sales. The 2026 sync stops on
           20/11, so opening the page on "today" would otherwise look broken. */
        IF @Date IS NULL
        BEGIN
            SELECT @Date = CAST(MAX(o.order_date) AS DATE)
            FROM dbo.orders o
            WHERE o.status = 'completed'
              AND o.order_type = 'sale'
              AND (@StoreId IS NULL OR o.store_id = @StoreId);
        END;

        IF @Date IS NULL
            SET @Date = CAST(SYSDATETIME() AS DATE);

        SELECT
            p.product_id,
            p.product_name,
            p.product_code,
            c.category_name,
            @Date AS sale_date,
            CAST(SUM(oi.quantity) AS DECIMAL(18,3)) AS total_quantity,
            CAST(SUM(oi.line_total) AS DECIMAL(18,2)) AS total_revenue
        FROM dbo.order_items oi
        JOIN dbo.orders o
          ON o.order_id = oi.order_id
        JOIN dbo.products p
          ON p.product_id = oi.product_id
        LEFT JOIN dbo.categories c
          ON c.category_id = p.category_id
        WHERE o.status = 'completed'
          AND o.order_type = 'sale'
          AND (@StoreId IS NULL OR o.store_id = @StoreId)
          AND o.order_date >= @Date
          AND o.order_date < DATEADD(DAY, 1, @Date)
        GROUP BY
            p.product_id,
            p.product_name,
            p.product_code,
            c.category_name
        ORDER BY
            total_quantity DESC,
            total_revenue DESC,
            p.product_name;

        IF @@TRANCOUNT > 0
            COMMIT TRANSACTION;
    END TRY
    BEGIN CATCH
        IF @@TRANCOUNT > 0
            ROLLBACK TRANSACTION;

        THROW;
    END CATCH
END;
GO


/* -------------------------------------------------------------------------
   2. sp_Dashboard_Overview

   Them @StoreId. Khi loc theo cua hang:
     - total_revenue / total_orders : chi tinh don cua cua hang do.
     - total_products              : so san pham dang ban trong cua hang
                                     (co ton kho), khong phai toan chuoi.
     - total_stores                : 1 (cua hang dang xem) hoac 0 neu khong ton tai.
     - total_inventory_value       : chi ton kho cua cua hang do.
     - total_alerts_unread         : chi canh bao cua cua hang do.
   ------------------------------------------------------------------------- */

CREATE OR ALTER PROCEDURE dbo.sp_Dashboard_Overview
    @StoreId INT = NULL
AS
BEGIN
    SET NOCOUNT ON;
    BEGIN TRY
        IF @@TRANCOUNT = 0 BEGIN TRANSACTION;

        DECLARE @total_revenue DECIMAL(18,2);
        DECLARE @total_orders INT;
        DECLARE @total_products INT;
        DECLARE @total_stores INT;
        DECLARE @total_inventory_value DECIMAL(18,2);
        DECLARE @total_alerts_unread INT;

        SELECT @total_revenue = ISNULL(SUM(total_amount), 0),
               @total_orders = COUNT(order_id)
        FROM dbo.orders
        WHERE (@StoreId IS NULL OR store_id = @StoreId);

        IF @StoreId IS NULL
        BEGIN
            SELECT @total_products = COUNT(*) FROM dbo.products WHERE is_active = 1;
            SELECT @total_stores = COUNT(*) FROM dbo.stores WHERE is_active = 1;
        END
        ELSE
        BEGIN
            SELECT @total_products = COUNT(DISTINCT i.product_id)
            FROM dbo.inventory i
            JOIN dbo.products p ON p.product_id = i.product_id
            WHERE i.store_id = @StoreId
              AND p.is_active = 1;

            SELECT @total_stores = COUNT(*)
            FROM dbo.stores
            WHERE store_id = @StoreId AND is_active = 1;
        END;

        SELECT @total_inventory_value = ISNULL(SUM(total_stock_value), 0)
        FROM dbo.v_product_stock_summary
        WHERE (@StoreId IS NULL OR store_id = @StoreId);

        SELECT @total_alerts_unread = COUNT(*)
        FROM dbo.alerts
        WHERE is_read = 0
          AND (@StoreId IS NULL OR store_id = @StoreId);

        SELECT
            @total_revenue          AS total_revenue,
            @total_orders           AS total_orders,
            @total_products         AS total_products,
            @total_stores           AS total_stores,
            @total_inventory_value  AS total_inventory_value,
            @total_alerts_unread    AS total_alerts_unread;

        IF @@TRANCOUNT > 0 COMMIT TRANSACTION;
    END TRY
    BEGIN CATCH
        IF @@TRANCOUNT > 0 ROLLBACK TRANSACTION;
        THROW;
    END CATCH
END;
GO


/* -------------------------------------------------------------------------
   3. sp_Dashboard_Revenue

   Them @StoreId vao WHERE. Filter nam o WHERE (khong phai trong CROSS APPLY)
   nen bucket thoi gian khong doi.
   ------------------------------------------------------------------------- */

CREATE OR ALTER PROCEDURE dbo.sp_Dashboard_Revenue
    @Period  VARCHAR(10) = 'month',
    @Year    INT         = NULL,
    @StoreId INT         = NULL
AS
BEGIN
    SET NOCOUNT ON;
    BEGIN TRY
        IF @@TRANCOUNT = 0 BEGIN TRANSACTION;

        IF @Period NOT IN ('day', 'week', 'month', 'year')
            THROW 50005, 'Period must be one of: day, week, month, year', 1;

        SELECT
            b.period_start,
            ISNULL(SUM(o.total_amount), 0)   AS revenue,
            COUNT(o.order_id)                AS order_count,
            ISNULL(SUM(o.total_quantity), 0) AS total_quantity
        FROM dbo.orders o
        CROSS APPLY (
            SELECT CASE @Period
                WHEN 'day'   THEN CAST(o.order_date AS DATE)
                WHEN 'week'  THEN DATEADD(DAY,
                                    -(DATEDIFF(DAY, CONVERT(DATE, '19000101', 112),
                                               CAST(o.order_date AS DATE)) % 7),
                                    CAST(o.order_date AS DATE))
                WHEN 'month' THEN DATEFROMPARTS(YEAR(o.order_date), MONTH(o.order_date), 1)
                ELSE              DATEFROMPARTS(YEAR(o.order_date), 1, 1)
            END AS period_start
        ) b
        WHERE (@StoreId IS NULL OR o.store_id = @StoreId)
          AND (@Year IS NULL
               OR (o.order_date >= DATEFROMPARTS(@Year, 1, 1)
                   AND o.order_date <  DATEFROMPARTS(@Year + 1, 1, 1)))
        GROUP BY b.period_start
        ORDER BY b.period_start;

        IF @@TRANCOUNT > 0 COMMIT TRANSACTION;
    END TRY
    BEGIN CATCH
        IF @@TRANCOUNT > 0 ROLLBACK TRANSACTION;
        THROW;
    END CATCH
END;
GO
