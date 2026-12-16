/* =============================================================================
   027 - Yellow-alert transfer suggestions
   -----------------------------------------------------------------------------
   Extends sp_Transfer_SuggestAI with a second group of suggestions:
   every active yellow alert (severity medium/warning) becomes a suggestion.

   For each (product, alert store):
     - Look for another store holding MORE stock than the product's average
       stock across stores (that store is the surplus source).
     - If found, suggest moving the excess into the alert store.
     - Otherwise fall back to the central warehouse (store_code KHO*) as the
       source ("Can dieu chuyen tu kho trung tam").
     - If the alert is already at the central warehouse (or there is none),
       suggest importing ("Can nhap them") with from = to = alert store.

   Existing surplus -> shortage pairs keep their original calculation and
   ordering (urgency, speed match, shortage, distance). They are capped by
   @Limit as before. Yellow-alert rows are appended AFTER them and are NOT
   cut by @Limit so every yellow product/store always appears.

   New output columns:
     suggestion_type = 'surplus_shortage' | 'yellow_alert'
     alert_level     = 'medium' | 'warning' (NULL for surplus_shortage)
     supply_mode     = 'store_surplus' | 'central_warehouse' |
                       'import_required' (NULL for surplus_shortage)

   Only CREATE OR ALTER sp_Transfer_SuggestAI. No table / view / index change.
   ============================================================================= */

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

        DECLARE @CentralStoreId INT = (
            SELECT TOP 1 store_id
            FROM dbo.stores
            WHERE store_code LIKE 'KHO%'
            ORDER BY store_id
        );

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
        ),
        base_ranked AS (
            SELECT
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
                @TargetDays AS target_days,
                CAST('surplus_shortage' AS VARCHAR(20)) AS suggestion_type,
                CAST(NULL AS VARCHAR(10)) AS alert_level,
                CAST(NULL AS VARCHAR(20)) AS supply_mode,
                ROW_NUMBER() OVER (
                    ORDER BY
                        CASE
                            WHEN sh.demand_category = 'HIGH' AND sp.demand_category = 'LOW' THEN 0
                            WHEN sh.days_cover < 3 THEN 1
                            WHEN sh.days_cover <= 7 THEN 2
                            ELSE 3
                        END ASC,
                        sh.shortage_qty DESC,
                        dbo.fn_StoreDistanceKm(sp.store_id, sh.store_id) ASC
                ) AS base_rn
            FROM surplus sp
            JOIN shortage sh ON sh.product_id = sp.product_id AND sh.rn = sp.rn
            JOIN dbo.products p ON p.product_id = sp.product_id
            JOIN dbo.stores fs ON fs.store_id = sp.store_id
            JOIN dbo.stores ts ON ts.store_id = sh.store_id
        ),
        base_limited AS (
            SELECT * FROM base_ranked WHERE base_rn <= @Limit
        ),
        -- Yellow alerts: one row per (product, store) with an active
        -- medium/warning alert. Resolved alerts are ignored.
        yellow_alerts AS (
            SELECT a.product_id,
                   a.store_id AS alert_store_id,
                   CAST(CASE WHEN SUM(CASE WHEN a.severity = 'warning' THEN 1 ELSE 0 END) > 0
                             THEN 'warning' ELSE 'medium' END AS VARCHAR(10)) AS alert_level
            FROM dbo.alerts a
            WHERE a.is_resolved = 0
              AND a.severity IN ('medium', 'warning')
              AND a.store_id IS NOT NULL
            GROUP BY a.product_id, a.store_id
        ),
        product_stock_avg AS (
            SELECT s.product_id, AVG(s.current_stock) AS avg_stock
            FROM stock s
            GROUP BY s.product_id
        ),
        yellow_surplus AS (
            SELECT s.store_id,
                   s.product_id,
                   s.current_stock,
                   CAST(s.current_stock - psa.avg_stock AS DECIMAL(15,3)) AS excess_qty
            FROM stock s
            JOIN product_stock_avg psa ON psa.product_id = s.product_id
            WHERE s.current_stock > psa.avg_stock
        ),
        yellow_candidates AS (
            SELECT ya.product_id,
                   ya.alert_store_id,
                   ya.alert_level,
                   ys.store_id AS candidate_store_id,
                   ys.current_stock AS candidate_stock,
                   ys.excess_qty,
                   ROW_NUMBER() OVER (
                       PARTITION BY ya.product_id, ya.alert_store_id
                       ORDER BY ys.excess_qty DESC,
                                dbo.fn_StoreDistanceKm(ys.store_id, ya.alert_store_id) ASC,
                                ys.store_id ASC
                   ) AS rn
            FROM yellow_alerts ya
            LEFT JOIN yellow_surplus ys
              ON ys.product_id = ya.product_id
             AND ys.store_id <> ya.alert_store_id
             AND ys.excess_qty >= @MinQty
        ),
        yellow_resolved AS (
            SELECT yc.product_id,
                   yc.alert_store_id,
                   yc.alert_level,
                   CASE
                       WHEN yc.candidate_store_id IS NOT NULL THEN yc.candidate_store_id
                       WHEN @CentralStoreId IS NOT NULL AND yc.alert_store_id <> @CentralStoreId
                           THEN @CentralStoreId
                       ELSE yc.alert_store_id
                   END AS from_store_id,
                   CASE
                       WHEN yc.candidate_store_id IS NOT NULL THEN 'store_surplus'
                       WHEN @CentralStoreId IS NOT NULL AND yc.alert_store_id <> @CentralStoreId
                           THEN 'central_warehouse'
                       ELSE 'import_required'
                   END AS supply_mode,
                   yc.excess_qty
            FROM yellow_candidates yc
            WHERE yc.rn = 1
        ),
        yellow_suggestions AS (
            SELECT
                y.product_id,
                p.product_code,
                p.product_name,
                p.unit,
                y.from_store_id,
                fs.store_code AS from_store_code,
                fs.store_name AS from_store_name,
                y.alert_store_id AS to_store_id,
                ts.store_code AS to_store_code,
                ts.store_name AS to_store_name,
                CAST(ISNULL(fst.current_stock, 0) AS DECIMAL(15,3)) AS from_stock,
                CAST(ISNULL(cf.predicted_qty, 0) AS DECIMAL(15,3)) AS from_predicted_qty,
                CAST(ISNULL(cf.daily_demand, 0) AS DECIMAL(15,3)) AS from_daily_demand,
                CAST(CASE WHEN cf.daily_demand > 0 THEN cf.days_cover ELSE 999999.0 END AS DECIMAL(15,3)) AS from_days_cover,
                CAST(ISNULL(cf.demand_category, 'MEDIUM') AS VARCHAR(10)) AS demand_category_from,
                CAST(ISNULL(tst.current_stock, 0) AS DECIMAL(15,3)) AS to_stock,
                CAST(ISNULL(ct.predicted_qty, 0) AS DECIMAL(15,3)) AS to_predicted_qty,
                CAST(ISNULL(ct.daily_demand, 0) AS DECIMAL(15,3)) AS to_daily_demand,
                CAST(CASE WHEN ct.daily_demand > 0 THEN ct.days_cover ELSE 999999.0 END AS DECIMAL(15,3)) AS to_days_cover,
                CAST(ISNULL(ct.demand_category, 'MEDIUM') AS VARCHAR(10)) AS demand_category_to,
                qty.qty AS surplus_qty,
                qty.qty AS shortage_qty,
                qty.qty AS suggested_qty,
                CAST(CASE
                         WHEN ct.demand_category = 'HIGH' AND cf.demand_category = 'LOW'
                             THEN 'CRITICAL'
                         ELSE 'WARNING'
                     END AS VARCHAR(10)) AS transfer_urgency,
                CASE WHEN ct.demand_category = 'HIGH' AND cf.demand_category = 'LOW'
                     THEN 1 ELSE 0 END AS speed_match,
                CASE WHEN y.supply_mode = 'import_required' THEN NULL
                     ELSE dbo.fn_StoreDistanceKm(y.from_store_id, y.alert_store_id) END AS distance_km,
                CAST(@ModelName AS VARCHAR(50)) AS model_name,
                ISNULL(ct.horizon_days, 30) AS horizon_days,
                @TargetDays AS target_days,
                CAST('yellow_alert' AS VARCHAR(20)) AS suggestion_type,
                y.alert_level,
                CAST(y.supply_mode AS VARCHAR(20)) AS supply_mode
            FROM yellow_resolved y
            JOIN dbo.products p ON p.product_id = y.product_id
            JOIN dbo.stores fs ON fs.store_id = y.from_store_id
            JOIN dbo.stores ts ON ts.store_id = y.alert_store_id
            LEFT JOIN stock fst ON fst.store_id = y.from_store_id AND fst.product_id = y.product_id
            LEFT JOIN stock tst ON tst.store_id = y.alert_store_id AND tst.product_id = y.product_id
            LEFT JOIN categorized cf ON cf.store_id = y.from_store_id AND cf.product_id = y.product_id
            LEFT JOIN categorized ct ON ct.store_id = y.alert_store_id AND ct.product_id = y.product_id
            LEFT JOIN product_stock_avg psa ON psa.product_id = y.product_id
            CROSS APPLY (
                SELECT CAST(CASE
                    WHEN y.supply_mode = 'store_surplus' THEN y.excess_qty
                    WHEN y.supply_mode = 'central_warehouse' THEN
                        CASE WHEN ISNULL(psa.avg_stock, 0) - ISNULL(tst.current_stock, 0) > @MinQty
                             THEN ISNULL(psa.avg_stock, 0) - ISNULL(tst.current_stock, 0)
                             ELSE @MinQty END
                    ELSE @MinQty END AS DECIMAL(15,3)) AS qty
            ) qty
        ),
        combined AS (
            SELECT
                product_id, product_code, product_name, unit,
                from_store_id, from_store_code, from_store_name,
                to_store_id, to_store_code, to_store_name,
                from_stock, from_predicted_qty, from_daily_demand, from_days_cover, demand_category_from,
                to_stock, to_predicted_qty, to_daily_demand, to_days_cover, demand_category_to,
                surplus_qty, shortage_qty, suggested_qty,
                transfer_urgency, speed_match, distance_km,
                model_name, horizon_days, target_days,
                suggestion_type, alert_level, supply_mode,
                0 AS result_group,
                base_rn,
                0 AS yellow_urgency_order
            FROM base_limited

            UNION ALL

            SELECT
                product_id, product_code, product_name, unit,
                from_store_id, from_store_code, from_store_name,
                to_store_id, to_store_code, to_store_name,
                from_stock, from_predicted_qty, from_daily_demand, from_days_cover, demand_category_from,
                to_stock, to_predicted_qty, to_daily_demand, to_days_cover, demand_category_to,
                surplus_qty, shortage_qty, suggested_qty,
                transfer_urgency, speed_match, distance_km,
                model_name, horizon_days, target_days,
                suggestion_type, alert_level, supply_mode,
                1 AS result_group,
                0 AS base_rn,
                CASE transfer_urgency
                    WHEN 'CRITICAL' THEN 0
                    WHEN 'WARNING' THEN 1
                    ELSE 2
                END AS yellow_urgency_order
            FROM yellow_suggestions
        )
        SELECT
            product_id, product_code, product_name, unit,
            from_store_id, from_store_code, from_store_name,
            to_store_id, to_store_code, to_store_name,
            from_stock, from_predicted_qty, from_daily_demand, from_days_cover, demand_category_from,
            to_stock, to_predicted_qty, to_daily_demand, to_days_cover, demand_category_to,
            surplus_qty, shortage_qty, suggested_qty,
            transfer_urgency, speed_match, distance_km,
            model_name, horizon_days, target_days,
            suggestion_type, alert_level, supply_mode
        FROM combined
        ORDER BY
            result_group ASC,
            base_rn ASC,
            yellow_urgency_order ASC,
            CASE WHEN distance_km IS NULL THEN 1 ELSE 0 END ASC,
            distance_km ASC,
            suggested_qty DESC,
            product_id ASC,
            to_store_id ASC;

        IF @@TRANCOUNT > 0 COMMIT TRANSACTION;
    END TRY
    BEGIN CATCH
        IF @@TRANCOUNT > 0 ROLLBACK TRANSACTION;
        THROW;
    END CATCH
END;
GO

PRINT N'027-alert-yellow-suggestions.sql applied.';
GO
