/* =========================================================================
   022 - SMART TRANSFER INSIGHTS (SQL Server)

   Chay file nay SAU database/03-migrations/021-forecast-store-filter.sql.

   Muc tieu:
     1. Them "toc do ban" cua tung cua hang trong mot cap dieu chuyen:
          demand_category_from  - toc do ban cua kho GUI
          demand_category_to    - toc do ban cua kho NHAN
        Gia tri: HIGH / MEDIUM / LOW, so sanh nhu cau/ngay cua cap do voi
        muc trung binh cua CHINH san pham do tren tat ca cua hang. Nho vay
        "ban chay / ban cham" la tuong doi giua cac chi nhanh, khong phu
        thuoc san pham ban nhieu hay ban it tuyet doi.

     2. Day muc do khan cap len CRITICAL khi:
          demand_category_to = 'HIGH'  (noi nhan dang ban rat chay)
          demand_category_from = 'LOW' (noi gui dang ban rat cham)
        Day la tieu chi thuong mai: chuyen hang tu noi e hang sang noi dang
        chay, toi uu doanh thu thay vi chi cuu kho thieu.

   KHONG doi cau truc bang, KHONG them procedure. Chi CREATE OR ALTER
   sp_Transfer_SuggestAI (da co tu migration 011, sua o 014 va 017).

   Sap xep moi:
     cap "nhan chay / gui cham" -> CRITICAL -> WARNING -> NORMAL,
     roi den luong thieu giam dan, roi khoang cach tang dan.

   File giu ASCII (comment tieng Anh) de chay duoc tren Windows PowerShell.

   Chay: sqlcmd -S "LAPTOP-I39E3UT2\SQLEXPRESS" -U sa -P <mat_khau> -C \
                 -d spoilage_predictor -I -b -i database\03-migrations\022-smart-transfer-insights.sql
   ========================================================================= */

SET QUOTED_IDENTIFIER ON;
SET ANSI_NULLS ON;
GO

CREATE OR ALTER PROCEDURE dbo.sp_Transfer_SuggestAI
    @TargetDays INT           = 14,
    @MinQty     DECIMAL(15,3) = 1,
    @Limit      INT           = 50,
    @ModelName  VARCHAR(50)   = 'prophet'
AS
BEGIN
    SET NOCOUNT ON;
    BEGIN TRY
        IF @@TRANCOUNT = 0 BEGIN TRANSACTION;

        IF @TargetDays IS NULL OR @TargetDays <= 0 SET @TargetDays = 14;
        IF @MinQty IS NULL OR @MinQty < 0 SET @MinQty = 1;
        IF @Limit IS NULL OR @Limit <= 0 SET @Limit = 50;
        IF @Limit > 200 SET @Limit = 200;

        ;WITH demand AS (
            SELECT f.store_id,
                   f.product_id,
                   COUNT(DISTINCT f.forecast_date) AS horizon_days,
                   SUM(f.predicted_quantity)        AS predicted_qty,
                   MAX(f.model_name)                AS model_name
            FROM dbo.forecasts f
            WHERE (@ModelName IS NULL OR f.model_name = @ModelName)
            GROUP BY f.store_id, f.product_id
        ),
        stock AS (
            SELECT i.store_id, i.product_id, SUM(i.quantity) AS current_stock
            FROM dbo.inventory i
            WHERE i.quantity > 0
            GROUP BY i.store_id, i.product_id
        ),
        calc AS (
            SELECT d.store_id,
                   d.product_id,
                   d.model_name,
                   d.horizon_days,
                   d.predicted_qty,
                   ISNULL(s.current_stock, 0) AS current_stock,
                   CASE WHEN d.horizon_days > 0
                        THEN d.predicted_qty / d.horizon_days ELSE 0 END AS daily_demand
            FROM demand d
            LEFT JOIN stock s ON s.store_id = d.store_id AND s.product_id = d.product_id
        ),
        scored AS (
            SELECT c.*,
                   CASE WHEN c.daily_demand > 0
                        THEN c.current_stock / c.daily_demand ELSE 999999.0 END AS days_cover,
                   CAST(CASE WHEN c.daily_demand > 0
                             THEN c.current_stock - c.daily_demand * @TargetDays
                             ELSE c.current_stock END AS DECIMAL(15,3)) AS surplus_qty,
                   CAST(CASE WHEN c.daily_demand > 0
                             THEN c.daily_demand * @TargetDays - c.current_stock
                             ELSE 0 END AS DECIMAL(15,3)) AS shortage_qty
            FROM calc c
        ),
        -- Average demand of the SAME product across all stores. Categories are
        -- relative: a product that sells 500/day everywhere has no HIGH store.
        product_avg AS (
            SELECT product_id, AVG(daily_demand) AS avg_daily
            FROM scored
            GROUP BY product_id
        ),
        categorized AS (
            SELECT sc.*,
                   CAST(CASE
                            WHEN pa.avg_daily > 0 AND sc.daily_demand >= pa.avg_daily * 1.15
                                THEN 'HIGH'
                            WHEN pa.avg_daily > 0 AND sc.daily_demand <= pa.avg_daily * 0.85
                                THEN 'LOW'
                            ELSE 'MEDIUM'
                        END AS VARCHAR(10)) AS demand_category
            FROM scored sc
            JOIN product_avg pa ON pa.product_id = sc.product_id
        ),
        surplus AS (
            SELECT c.*,
                   ROW_NUMBER() OVER (
                       PARTITION BY c.product_id ORDER BY c.surplus_qty DESC
                   ) AS rn
            FROM categorized c
            WHERE c.surplus_qty >= @MinQty
        ),
        shortage AS (
            SELECT c.*,
                   ROW_NUMBER() OVER (
                       PARTITION BY c.product_id ORDER BY c.shortage_qty DESC
                   ) AS rn
            FROM categorized c
            WHERE c.shortage_qty >= @MinQty
        )
        SELECT TOP (@Limit)
            sp.product_id,
            p.product_code,
            p.product_name,
            p.unit,
            sp.store_id        AS from_store_id,
            fs.store_code      AS from_store_code,
            fs.store_name      AS from_store_name,
            sh.store_id        AS to_store_id,
            ts.store_code      AS to_store_code,
            ts.store_name      AS to_store_name,
            sp.current_stock   AS from_stock,
            sp.predicted_qty   AS from_predicted_qty,
            sp.daily_demand    AS from_daily_demand,
            sp.days_cover      AS from_days_cover,
            sp.demand_category AS demand_category_from,
            sh.current_stock   AS to_stock,
            sh.predicted_qty   AS to_predicted_qty,
            sh.daily_demand    AS to_daily_demand,
            sh.days_cover      AS to_days_cover,
            sh.demand_category AS demand_category_to,
            sp.surplus_qty,
            sh.shortage_qty,
            CAST(CASE WHEN sp.surplus_qty < sh.shortage_qty
                      THEN sp.surplus_qty ELSE sh.shortage_qty END AS DECIMAL(15,3)) AS suggested_qty,
            -- Urgency is about the RECEIVING store, with one commercial boost:
            -- a fast-moving receiver fed from a slow-moving sender becomes
            -- CRITICAL even when it can still cover more than 3 days.
            CAST(CASE
                     WHEN sh.demand_category = 'HIGH' AND sp.demand_category = 'LOW'
                         THEN 'CRITICAL'
                     WHEN sh.days_cover < 3 THEN 'CRITICAL'
                     WHEN sh.days_cover <= 7 THEN 'WARNING'
                     ELSE 'NORMAL'
                 END AS VARCHAR(10)) AS transfer_urgency,
            CASE WHEN sh.demand_category = 'HIGH' AND sp.demand_category = 'LOW'
                 THEN 1 ELSE 0 END AS speed_match,
            dbo.fn_StoreDistanceKm(sp.store_id, sh.store_id) AS distance_km,
            sp.model_name,
            sp.horizon_days,
            @TargetDays AS target_days
        FROM surplus sp
        JOIN shortage sh ON sh.product_id = sp.product_id AND sh.rn = sp.rn
        JOIN dbo.products p ON p.product_id = sp.product_id
        JOIN dbo.stores fs ON fs.store_id = sp.store_id
        JOIN dbo.stores ts ON ts.store_id = sh.store_id
        ORDER BY
            CASE
                WHEN sh.demand_category = 'HIGH' AND sp.demand_category = 'LOW' THEN 0
                WHEN sh.days_cover < 3 THEN 1
                WHEN sh.days_cover <= 7 THEN 2
                ELSE 3
            END ASC,
            sh.shortage_qty DESC,
            dbo.fn_StoreDistanceKm(sp.store_id, sh.store_id) ASC;

        IF @@TRANCOUNT > 0 COMMIT TRANSACTION;
    END TRY
    BEGIN CATCH
        IF @@TRANCOUNT > 0 ROLLBACK TRANSACTION;
        THROW;
    END CATCH
END;
GO

PRINT N'022-smart-transfer-insights.sql applied.';
GO
