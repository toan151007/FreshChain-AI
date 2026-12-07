"""
M2 - Thu vien mo hinh du bao 30 ngay (Prophet / XGBoost / ARIMA).

File nay chi chua PHAN MO HINH, khong mo ket noi database. Nho vay no dung
duoc cho ca ba duong chay:

    - `forecast_next_month_sqlserver.py` : doc du lieu tu SQL Server bang
      pyodbc, goi cac ham o day, roi ghi ket qua vao bang `forecasts`.
    - Notebook nghien cuu     : import truc tiep de thu nghiem tham so.
    - Kiem thu don vi         : gia lap `history` bang DataFrame, khong can DB.

Muc dich
--------
M1 da chay 3 mo hinh tren 100 cap (san pham x cua hang) va luu RMSE/MAE/MAPE
vao ai-model/outputs/model_metrics_all.csv. Cac ham o day dung ket qua do de:

    1. Chon MO HINH TOT NHAT cho tung cap (theo RMSE thap nhat tren tap test).
    2. Train lai tren TOAN BO du lieu 2013-2017 (khong cat test set ra nua,
       vi muc dich la du bao tuong lai chu khong phai danh gia).
    3. Du bao 30 ngay 01/01/2018 - 30/01/2018.

Vi sao khong dung lam tron xuong 0
---------------------------------
Schema `forecasts` co CHECK (predicted_quantity >= 0) nen CAN lam tron xuong 0.
Lam tron xuong 0 san khong ton tai hau qua (nhieu mat hang ban > 900/ngay), va
lam tron xuong 0 lam sai lech don nho khong du nghia. Dinh nghia san luon la
so luong ban duoc, so thuc nen giu nguyen phan thap.

Khoang tin cay
--------------
Tat ca 3 mo hinh deu tra ve khoang [lower, upper] theo cung mot cach de
cac cap van duoc so sanh cong bang:
    - Prophet : lay truc tiep yhat_lower / yhat_upper cua model (interval 95%).
    - XGBoost : dung +- 1,96 * RMSE cua tap train (mo hinh khong xuat khoang).
    - ARIMA   : lay truc tiep khoang +-1,96*sigma cua best.resid.
Khac nhau ve co che, nhung cung dua tren sai so cua chinh mo hinh do tren tap
du lieu - day la cach lam chuan khi so sanh nhieu mo hinh tren cung mot du lieu.

De quy XGBoost (quan trong)
---------------------------
XGBoost dua vao cac dac trung lag_1..lag_28 va roll_mean_7/28. Khi du bao 30 ngay
toi, ta KHONG co gia tri thuc te cua nhung ngay do. Neu dung san gia tri thuc te
vao => RO RI DU LIEU va RMSE dep khoe. Phai dung GIA TRI DU BAO truoc do:

    du_bao_ngay_1 = f(lag tu du lieu thuc te den ngay hien tai)
    du_bao_ngay_2 = f(lag trong do 1 ngay hien la du_bao_ngay_1)
    ...

Tinh sat thuc te: XGBoost o che do one-step duoc dua nhanh hon, nhung khi can
du bao 30 ngay thi van phai de quy. Do la ly do ARIMA/Prophet thuong y hon
voi chuoi dai. Ket qua nay duoc ghi lai trong tai lieu danh gia.

Cong thuc recommended_import_qty
--------------------------------
Voi moi ngay d trong chu ky du bao:

    nhau_cu_tich_luy(d) = tong du bao tu ngay 01/01 den het ngay d
    ton_kho_an_toan     = tong (upper - predicted) tren ca chu ky 30 ngay
    recommended(d)      = MAX(0, nhau_cu_tich_luy(d) + ton_kho_an_toan - ton_hien_tai)
    recommended(d)      = MIN(recommended(d), max_stock - ton_hien_tai)

Y nghia: ngay d la muc dich dinh muc ton cho TOT HON cac ngay truoc do. Nho
vay nguoi quan ly nhin 1 so duoc "can nhap bao nhieu de phu toi ngay d".
`max_stock` chan tren de khong de xuat nhap vuot nang sua chua (sinh lang phich).

Tien an thoi han
----------------
Schema ghi ro: "while also checking expiry dates so we never suggest importing
goods with a shelf life that is too short". Voi mat hang nhanh, khong nhap
hang so cho mot chu ky dai hon han su dung cua no - hang se huong den khi ban
duoc. Ham `compute_recommended` ap dung: neu han su dung < chu ky du bao thi
chan tren bang `max(dem_nhu_cau_trong_han, ton_kho_an_toan)`.
"""

from __future__ import annotations

import warnings
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")

PROJECT_ROOT = Path(__file__).resolve().parents[2]
OUTPUT_DIR = PROJECT_ROOT / "ai-model" / "outputs"

METRICS_FILE = OUTPUT_DIR / "model_metrics_all.csv"

# Chu ky du bao: 30 ngay dau nam 2018, ngay sau ngay cuoi cua du lieu (2017-12-31)
FORECAST_START = date(2018, 1, 1)
HORIZON_DAYS = 30

# Chi so tin cay 95% - dung chung cho ca 3 mo hinh
Z_95 = 1.96

# Tham so Prophet da chot trong AGENTS.md (chon theo tap validation)
PROPHET_PARAMS = {
    "changepoint_prior_scale": 0.01,
    "seasonality_mode": "multiplicative",
    "yearly_seasonality": 20,
}

DATA_START = "2013-01-01"
DATA_END = "2018-01-01"

US_HOLIDAY_HINT = (
    "Dung cung bo ngay le Hoa Ky cho ca 3 mo hinh - du lieu la cua Walmart (Hoa Ky)."
)


def get_us_holidays():
    import holidays as holidays_lib

    return holidays_lib.country_holidays("US", years=range(2013, 2020))


# =============================================================================
#  DU BAO TUNG MO HINH
# =============================================================================

def forecast_prophet(history: pd.DataFrame, future_dates: pd.DataFrame):
    from prophet import Prophet

    hol = get_us_holidays()
    hol_df = pd.DataFrame([{"ds": d, "holiday": n} for d, n in hol.items()])

    model = Prophet(
        changepoint_prior_scale=PROPHET_PARAMS["changepoint_prior_scale"],
        seasonality_mode=PROPHET_PARAMS["seasonality_mode"],
        yearly_seasonality=PROPHET_PARAMS["yearly_seasonality"],
        weekly_seasonality=True,
        daily_seasonality=False,
        holidays=hol_df,
        interval_width=0.95,
    )
    model.fit(pd.DataFrame({"ds": history["sale_date"], "y": history["y"]}))
    # Phai truyen SERIES ("ds"), khong phai ca DataFrame - pandas 3.0 se
    # co DataFrame la mot gia tri scalar va bao loi.
    fc = model.predict(pd.DataFrame({"ds": future_dates["sale_date"]}))
    return (fc["yhat"].to_numpy(),
            fc["yhat_lower"].to_numpy(),
            fc["yhat_upper"].to_numpy())


def _make_features(dates: pd.Series, y: np.ndarray, us_holidays) -> pd.DataFrame:
    """Tao day dac trung XGBoost tu chuoi (dates, y) da noi san."""
    out = pd.DataFrame({"sale_date": dates, "y": y})
    for lag in [1, 2, 3, 4, 5, 6, 7, 14, 28]:
        out[f"lag_{lag}"] = out["y"].shift(lag)
    out["roll_mean_7"] = out["y"].shift(1).rolling(window=7).mean()
    out["roll_mean_28"] = out["y"].shift(1).rolling(window=28).mean()
    out["dow"] = out["sale_date"].dt.dayofweek
    out["month"] = out["sale_date"].dt.month
    out["is_weekend"] = (out["dow"] >= 5).astype(int)
    out["trend"] = np.arange(len(out))
    out["is_holiday"] = out["sale_date"].isin(us_holidays).astype(int)
    return out


XGB_FEATURE_COLS = [
    "lag_1", "lag_2", "lag_3", "lag_4", "lag_5", "lag_6", "lag_7",
    "lag_14", "lag_28", "roll_mean_7", "roll_mean_28",
    "dow", "month", "is_weekend", "trend", "is_holiday",
]


def forecast_xgboost(history: pd.DataFrame, future_dates: pd.DataFrame):
    """
    XGBoost voi dac trung lag - du bao DE QUY.

    28 ngay dau khong co gia tri lag -> cat khoi tap train (nhu M1).
    """
    from xgboost import XGBRegressor

    us_holidays = get_us_holidays()

    all_dates = pd.concat(
        [history["sale_date"], future_dates["sale_date"]], ignore_index=True
    )
    feats = _make_features(all_dates, np.concatenate([
        history["y"].to_numpy(), np.zeros(len(future_dates))
    ]), us_holidays)

    n_hist = len(history)
    train = feats.iloc[:n_hist].dropna(subset=XGB_FEATURE_COLS)
    X_train, y_train = train[XGB_FEATURE_COLS], train["y"]

    model = XGBRegressor(
        n_estimators=300, max_depth=5, learning_rate=0.05,
        subsample=0.9, colsample_bytree=0.9,
        objective="reg:squarederror", random_state=42, verbosity=0,
    )
    model.fit(X_train, y_train)

    # Sai so tren tap train -> dung lam co hoang tin cay
    resid = y_train.to_numpy() - model.predict(X_train)
    sigma = float(np.sqrt(np.mean(resid**2)))

    # De quy: cap nhat y bang gia tri du bao truoc do roi tinh lai dac trung
    work = feats.copy()
    y_work = work["y"].to_numpy().astype(float)
    preds = []

    for i in range(n_hist, len(work)):
        row = _make_features(
            work["sale_date"].iloc[: i + 1], y_work[: i + 1], us_holidays
        ).iloc[i]
        x = row[XGB_FEATURE_COLS].to_frame().T.astype(float)
        p = float(model.predict(x)[0])
        y_work[i] = p          # gan gia tri du bao vao chuoi cho cac ngay sau
        preds.append(p)

    preds = np.asarray(preds)
    return preds, np.clip(preds - Z_95 * sigma, 0, None), preds + Z_95 * sigma


def forecast_arima(history: pd.DataFrame, n: int):
    from statsmodels.tsa.arima.model import ARIMA

    smooth = history["y"].rolling(window=3, min_periods=1).mean().fillna(history["y"])

    best, best_aic = None, float("inf")
    for order in [(1, 1, 1), (2, 1, 1), (1, 1, 2), (2, 1, 2), (1, 0, 1), (2, 0, 1)]:
        try:
            fitted = ARIMA(smooth.to_numpy(), order=order,
                           seasonal_order=(0, 0, 0, 0)).fit()
            if fitted.aic < best_aic:
                best_aic, best = fitted.aic, fitted
        except Exception:
            continue

    if best is None:
        raise RuntimeError("ARIMA: khong tim duoc cap (p,d,q) phu hop")

    pred = np.asarray(best.forecast(steps=n))
    sigma = float(np.std(best.resid))
    return pred, np.clip(pred - Z_95 * sigma, 0, None), pred + Z_95 * sigma


# =============================================================================
#  recommended_import_qty
# =============================================================================

def compute_recommended(pred: np.ndarray, upper: np.ndarray,
                        on_hand: float, max_stock, shelf_life_days: int):
    """
    recommended(d) = MAX(0, nhau_cu_tich_luy(d) + ton_kho_an_toan - ton_hien_tai)

    Chu ky lai (ngay 30) la muc tien an cho ca thang - nha nhap mot lan
    chu khong phai nhap tung ngay.
    """
    cum_demand = np.cumsum(pred)
    safety = float(np.sum(upper - pred))      # tong bien do bat dinh cua ca chu ky
    need = cum_demand + safety - on_hand
    need = np.maximum(need, 0.0)

    # Chan tren: khong vuot nang sua chua
    headroom = None
    if max_stock is not None:
        headroom = max(float(max_stock) - on_hand, 0.0)
        need = np.minimum(need, headroom)

    # Chan do han su dung: khong de xuat nhap hang so cho mot chu ky
    # dai hon thoi han cua mat hang - hang nhap se huong truoc khi ban duoc.
    if 0 < shelf_life_days < HORIZON_DAYS:
        feasible = float(np.sum(pred[: max(shelf_life_days, 1)])) + safety
        need = np.minimum(need, max(feasible, 0.0))

    # NHU CAU THUAN: gia tri truoc khi chan theo max_stock.
    # Giu lai de bao cao trung thuc xem co bao cap nao dang bi chan boi
    # max_stock hay khong - neu khong luu, ta khong phan biet duoc
    # "can nhap it" voi "bi max_stock chan".
    raw = np.maximum(np.cumsum(pred) + safety - on_hand, 0.0)
    return need, raw
