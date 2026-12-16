"""
Router cho nghiep vu dieu chuyen hang giua cua hang (stock transfer).

Quy trinh trang thai (khop CHECK constraint trong database):

    proposed -> pending -> approved -> in_transit -> received
    proposed | pending -> rejected | cancelled

Phan quyen:
- staff duoc tao de xuat, gui duyet, huy, xac nhan giao (ship) va nhan hang.
- owner/manager duoc duyet hoac tu choi.
- Khi `received`, Stored Procedure tu tru kho nguon (FEFO) va cong kho dich
  trong CUNG mot transaction, kem 2 dong inventory_transactions.

Router nay khong tu tinh toan gi: moi thao tac chi la mot lan goi
`EXEC dbo.sp_Transfer_...`. Loi nghiep vu 50001-50005 duoc map sang HTTP
trong `app.database.map_sqlserver_error`.
"""

import unicodedata
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pyodbc import Error as PyodbcError

from app.database import DbSession, get_db, map_sqlserver_error
from app.dependencies import CurrentUser, require_permission, require_role
from app.schemas.transfer_schema import (
    TransferCreate,
    TransferDecision,
    TransferPage,
    TransferRead,
    TransferStatus,
    TransferSuggestion,
    TransferSummary,
)

router = APIRouter(prefix="/transfers", tags=["transfers"])

# Trang thai theo dung thu tu hien thi tren thanh quy trinh.
STATUS_ORDER = [
    "proposed",
    "pending",
    "approved",
    "in_transit",
    "received",
    "rejected",
    "cancelled",
]

ANY_STAFF = ("owner", "manager", "staff")
MANAGER_ONLY = ("owner", "manager")

MODEL_NAME_PATTERN = "^(prophet|xgboost|arima|moving_average|naive)$"


def _f(value) -> float:
    """Coerce a NUMERIC aggregate to float; None becomes 0.0."""
    return 0.0 if value is None else float(value)


def _vi_num(value: float, digits: int = 0) -> str:
    """Format a number the Vietnamese way: dot thousands, comma decimals."""
    text = f"{value:,.{digits}f}"
    return text.replace(",", "_").replace(".", ",").replace("_", ".")


def _priority_for_days(days_cover: float) -> str:
    """Map so ngay phu vu con lai sang muc uu tien dieu chuyen."""
    if days_cover < 7:
        return "urgent"
    if days_cover < 14:
        return "high"
    if days_cover < 21:
        return "normal"
    return "low"


URGENCY_LABELS = {
    "CRITICAL": "Khẩn cấp",
    "WARNING": "Cảnh báo",
    "NORMAL": "Bình thường",
}

# ---------------------------------------------------------------------------
# Vietnamese wording for the English messages thrown by the transfer
# procedures. The database stays ASCII (project rule), so translation happens
# at the API boundary, right where `map_sqlserver_error` has already pulled the
# message out of the pyodbc tuple.
# ---------------------------------------------------------------------------
TRANSFER_ERROR_VI = {
    "the source store does not have enough stock for this transfer":
        "Không đủ số lượng tồn kho tại cửa hàng gửi để thực hiện điều chuyển. "
        "Vui lòng kiểm tra lại số lượng tồn thực tế.",
    "the source store does not have enough stock any more":
        "Không đủ số lượng tồn kho tại cửa hàng gửi để hoàn tất điều chuyển. "
        "Vui lòng kiểm tra lại số lượng tồn thực tế.",
    "the source batch does not have enough quantity":
        "Lô hàng nguồn không còn đủ số lượng để điều chuyển. "
        "Vui lòng chọn lô khác hoặc kiểm tra lại tồn kho.",
    "the source batch for this transfer no longer exists":
        "Lô hàng nguồn của yêu cầu này không còn tồn tại. "
        "Vui lòng kiểm tra lại tồn kho.",
    "transfer request not found": "Không tìm thấy yêu cầu điều chuyển.",
    "only a proposed transfer can be submitted for approval":
        "Chỉ yêu cầu ở trạng thái Đề xuất mới có thể gửi duyệt.",
    "only a proposed or pending transfer can be approved":
        "Chỉ yêu cầu ở trạng thái Đề xuất hoặc Chờ duyệt mới có thể duyệt.",
    "only a proposed or pending transfer can be rejected":
        "Chỉ yêu cầu ở trạng thái Đề xuất hoặc Chờ duyệt mới có thể từ chối.",
    "only a proposed or pending transfer can be cancelled":
        "Chỉ yêu cầu ở trạng thái Đề xuất hoặc Chờ duyệt mới có thể huỷ.",
    "only an approved transfer can be shipped":
        "Chỉ yêu cầu đã được duyệt mới có thể xác nhận giao hàng.",
    "only a transfer in transit can be completed":
        "Chỉ yêu cầu đang trên đường vận chuyển mới có thể xác nhận đã nhận.",
    "from_store_id does not exist": "Cửa hàng gửi không tồn tại.",
    "to_store_id does not exist": "Cửa hàng nhận không tồn tại.",
    "from_store_id and to_store_id must be different":
        "Cửa hàng gửi và cửa hàng nhận phải khác nhau.",
    "product_id does not exist": "Sản phẩm không tồn tại.",
    "quantity must be greater than 0": "Số lượng điều chuyển phải lớn hơn 0.",
    "priority is not valid": "Mức ưu tiên không hợp lệ.",
    "status is not valid": "Trạng thái không hợp lệ.",
    "a transfer with this code already exists":
        "Mã yêu cầu điều chuyển đã tồn tại.",
}


def _transfer_error(exc: Exception) -> HTTPException:
    """
    Map a pyodbc error to HTTP, then translate the message when it is one of
    the known transfer messages.

    Keeps `map_sqlserver_error` as the single place that decides status codes:
    this wrapper only rewrites the wording, so an unknown error still falls
    through unchanged instead of becoming a generic "something failed".
    """
    error = map_sqlserver_error(exc)
    detail = error.detail
    if isinstance(detail, str):
        key = " ".join(detail.strip().rstrip(".").lower().split())
        translated = TRANSFER_ERROR_VI.get(key)
        if translated:
            return HTTPException(status_code=error.status_code, detail=translated)
    return error


def _urgency_label(code: str | None) -> str:
    """Ma khan cap (CRITICAL/WARNING/NORMAL) -> nhan tieng Viet."""
    return URGENCY_LABELS.get((code or "").upper(), URGENCY_LABELS["NORMAL"])


# ---------------------------------------------------------------------------
# Human friendly unit for a suggestion. The database already stores a short
# ASCII `unit` code ("hop", "goi") and the seed product names have no tones
# ("Nuoc sui 330ml"). Matching a tone-less key makes the same keyword work for
# both the Vietnamese wording and the data actually stored. No SP/table change.
# ---------------------------------------------------------------------------
UNIT_LABELS = {
    "chai": "chai",
    "lon": "lon",
    "kg": "kg",
    "hop": "hộp",
    "goi": "gói",
    "cai": "cái",
    "thung": "thùng",
    "tube": "tuýp",
    "bo": "bó",
}
DEFAULT_UNIT = "sản phẩm"


def _unit_key(text: str | None) -> str:
    """Lowercase and strip tones, so 'suối' and 'suoi' match the same rule."""
    value = unicodedata.normalize("NFD", str(text or "").lower())
    value = "".join(ch for ch in value if unicodedata.category(ch) != "Mn")
    return value.replace("đ", "d")


def _display_unit(row: dict) -> str:
    """Resolve a display unit from the product name, category or stored code."""
    name = _unit_key(row.get("product_name"))
    category = _unit_key(row.get("category_name"))
    stored_raw = str(row.get("unit") or "").strip()
    stored = _unit_key(stored_raw)

    # Drinks: a 330ml can is "lon", other water bottles are "chai".
    if "bo huc" in name or "ngot" in name or "330ml" in name:
        return "lon"
    if "nuoc" in name or "suoi" in name:
        return "chai"

    # Meat is sold by weight. "bo huc" was matched above.
    if "thit" in name or " heo" in name or " bo " in f" {name} ":
        return "kg"

    # Yogurt and ice cream go by box. Toothpaste/sunscreen also contain
    # "kem" but are not food; their stored unit is kept below.
    if "sua chua" in name or ("kem" in name and "dairy" in category):
        return UNIT_LABELS["hop"]

    # Bakery, candy and dry snacks go by pack.
    if "banh" in name or "keo" in name or " mi" in f" {name} " or "hat " in f"{name} ":
        return UNIT_LABELS["goi"]

    # A stored code is more precise than a generic category guess.
    if stored in UNIT_LABELS:
        return UNIT_LABELS[stored]
    if stored_raw:
        return stored_raw

    # Category fallback, then the neutral wording requested for unknown items.
    for keyword, code in (
        ("fresh food", "kg"),
        ("beverages", "chai"),
        ("dairy", "hop"),
        ("snacks", "goi"),
    ):
        if keyword in category:
            return UNIT_LABELS[code]
    return DEFAULT_UNIT


def _build_reason(row: dict, numbers: dict) -> str:
    """
    Cau giai thich ngan gon (vai chu so, khong phai doan van) cho moi goi y.

    Man hinh khong con hien khoi "Ly do goi y" dai dong: nguoi dung doc the
    nhan (xem `_build_tags`) la du hieu, con day la cau tom tat de luu vao
    ghi chu khi tao yeu cau dieu chuyen.

    Truong hop dac biet "noi nhan ban rat chay, noi gui ban rat cham" dung
    dung cau nghiep vu: day la ly do thuong mai, khong chi la cuu kho thieu.
    """
    unit = numbers["unit"]
    target = numbers["target"]
    to_daily = numbers["to_daily"]
    to_cover = numbers["to_cover"]
    surplus = numbers["surplus"]
    suggested = numbers["suggested"]
    distance = numbers["distance"]
    from_category = numbers["from_category"]
    to_category = numbers["to_category"]

    from_code = row.get("from_store_code") or f"CH{row['from_store_id']}"
    to_code = row.get("to_store_code") or f"CH{row['to_store_id']}"

    if to_category == "HIGH" and from_category == "LOW":
        return (
            f"{to_code} đang bán rất chạy mặt hàng này "
            f"({_vi_num(to_daily, 1)} {unit}/ngày), trong khi {from_code} bán rất chậm "
            f"({_vi_num(numbers['from_daily'], 1)} {unit}/ngày). "
            "Nên điều chuyển để tối ưu doanh thu."
        )

    head = f"{to_code} chỉ còn đủ bán {_vi_num(to_cover, 1)} ngày"
    body = f"{from_code} dư {_vi_num(surplus)} {unit} so với mức {target} ngày"
    tail = f"Nên chuyển {_vi_num(suggested)} {unit}"
    if distance is not None:
        tail += f" (cách {_vi_num(distance, 1)} km)"
    return f"{head}; {body}. {tail}."


def _build_tags(row: dict, urgency: str, numbers: dict) -> list[str]:
    """
    Nhan ngan gon cho giao dien the (badge). Thu tu co y nghia: muc do khan
    cap truoc, roi tinh trang ton kho, roi toc do ban cua hai dau.

    Nhan "Ton kho cao" chi hien khi kho gui du tu 2 lan muc phuc vu muc tieu
    tro len - neu gan cho moi goi y (moi goi y deu du it nhat @TargetDays) thi
    the nay vo nghia.
    """
    tags: list[str] = []
    if urgency == "CRITICAL":
        tags.append("Khẩn cấp")
    elif urgency == "WARNING":
        tags.append("Cảnh báo")

    if numbers["from_cover"] >= numbers["target"] * 2:
        tags.append("Tồn kho cao")

    from_code = row.get("from_store_code") or f"CH{row['from_store_id']}"
    to_code = row.get("to_store_code") or f"CH{row['to_store_id']}"

    if numbers["to_category"] == "HIGH":
        tags.append(f"Bán rất chạy tại {to_code}")
    if numbers["from_category"] == "LOW":
        tags.append(f"Bán chậm tại {from_code}")
    return tags


def _yellow_supply_mode(row: dict) -> str:
    """Resolve how a yellow-alert suggestion can be supplied."""
    mode = (row.get("supply_mode") or "").lower()
    if mode in ("store_surplus", "central_warehouse", "import_required"):
        return mode
    # Fallback for an old cached row: same store means it must be imported.
    if row.get("from_store_id") == row.get("to_store_id"):
        return "import_required"
    if str(row.get("from_store_code") or "").upper().startswith("KHO"):
        return "central_warehouse"
    return "store_surplus"


def _build_yellow_reason(row: dict, numbers: dict, mode: str) -> str:
    """Short Vietnamese explanation for a yellow-alert suggestion."""
    unit = numbers["unit"]
    suggested = numbers["suggested"]
    distance = numbers["distance"]
    from_code = row.get("from_store_code") or f"CH{row['from_store_id']}"
    to_code = row.get("to_store_code") or f"CH{row['to_store_id']}"
    alert_text = "Cảnh báo vàng hàng sắp hết hạn" if (row.get("alert_level") or "") != "warning" else "Cảnh báo vàng"

    if mode == "import_required":
        return (
            f"{to_code} đang có {alert_text.lower()}, chưa có kho dư hoặc kho trung tâm "
            f"để điều phối. Cần nhập thêm {_vi_num(suggested)} {unit}."
        )
    if mode == "central_warehouse":
        distance_text = f" (cách {_vi_num(distance, 1)} km)" if distance is not None else ""
        return (
            f"{to_code} đang có {alert_text.lower()} và chưa có cửa hàng nào dư mặt hàng này. "
            f"Cần điều chuyển từ kho trung tâm {from_code}: {_vi_num(suggested)} {unit}{distance_text}."
        )
    distance_text = f" (cách {_vi_num(distance, 1)} km)" if distance is not None else ""
    return (
        f"{to_code} đang có {alert_text.lower()}; {from_code} đang dư "
        f"{_vi_num(numbers['surplus'])} {unit} so với mức trung bình. "
        f"Nên điều chuyển {_vi_num(suggested)} {unit}{distance_text}."
    )


def _build_yellow_tags(row: dict, urgency: str, numbers: dict, mode: str) -> list[str]:
    """Badges for a yellow-alert suggestion: alert first, then supply mode."""
    tags: list[str] = ["Cảnh báo vàng"]
    if urgency == "CRITICAL":
        tags.append("Khẩn cấp")
    if mode == "central_warehouse":
        tags.append("Kho trung tâm")
    elif mode == "import_required":
        tags.append("Cần nhập thêm")

    from_code = row.get("from_store_code") or f"CH{row['from_store_id']}"
    to_code = row.get("to_store_code") or f"CH{row['to_store_id']}"
    if mode == "store_surplus":
        if numbers["to_category"] == "HIGH":
            tags.append(f"Bán rất chạy tại {to_code}")
        if numbers["from_category"] == "LOW":
            tags.append(f"Bán chậm tại {from_code}")
    return tags


def _to_read(row: dict) -> dict:
    """Ghep cac cot phang cua SP thanh object long (from_store/to_store/product)."""
    row = dict(row)
    row["from_store"] = {
        "store_id": row.get("from_store_id"),
        "store_code": row.get("from_store_code"),
        "store_name": row.get("from_store_name"),
    }
    row["to_store"] = {
        "store_id": row.get("to_store_id"),
        "store_code": row.get("to_store_code"),
        "store_name": row.get("to_store_name"),
    }
    row["product"] = {
        "product_id": row.get("product_id"),
        "product_code": row.get("product_code"),
        "product_name": row.get("product_name"),
    }
    return row


def _get_row(db: DbSession, transfer_id: int) -> dict:
    """Doc mot yeu cau; SP nem 50001 (-> 404) khi khong ton tai."""
    try:
        row = db.one("sp_Transfer_Get", {"TransferId": transfer_id})
    except PyodbcError as exc:
        raise _transfer_error(exc) from exc
    if row is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Transfer request {transfer_id} not found",
        )
    return _to_read(row)


def _run_action(
    db: DbSession, sp_name: str, transfer_id: int, params: dict | None = None
) -> dict:
    """
    Goi mot SP chuyen trang thai va tra ve dong vua cap nhat.

    Moi SP trong nhom nay deu `EXEC sp_Transfer_Get` sau khi COMMIT, nen
    result set dau tien chinh la dong day du.
    """
    payload = {"TransferId": transfer_id}
    if params:
        payload.update(params)
    try:
        row = db.one(sp_name, payload)
    except PyodbcError as exc:
        raise _transfer_error(exc) from exc
    if row is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Transfer request {transfer_id} not found",
        )
    return _to_read(row)


# NOTE: `/summary` phai khai bao TRUOC `/{transfer_id}`, neu khong FastAPI se
# co gang parse chuoi "summary" thanh int va tra 422.
@router.get(
    "/summary",
    response_model=TransferSummary,
    summary="Dem yeu cau dieu chuyen theo trang thai",
)
def transfer_summary(db: DbSession = Depends(get_db)) -> TransferSummary:
    try:
        sets = db.call("sp_Transfer_Summary")
    except PyodbcError as exc:
        raise _transfer_error(exc) from exc

    counts = {code: 0 for code in STATUS_ORDER}
    for row in sets[0] if sets else []:
        code = row.get("status")
        if code in counts:
            counts[code] = int(row.get("total") or 0)

    totals = (sets[1][0] if len(sets) > 1 and sets[1] else {}) or {}
    return TransferSummary(
        counts=counts,
        total=int(totals.get("total") or 0),
        total_quantity=float(totals.get("total_quantity") or 0),
        in_transit_quantity=float(totals.get("in_transit_quantity") or 0),
    )


# NOTE: `/suggestions` phai khai bao TRUOC `/{transfer_id}` (giong `/summary`).
@router.get(
    "/suggestions",
    response_model=list[TransferSuggestion],
    summary="Goi y dieu chuyen tu AI (du bao vs ton kho)",
)
def transfer_suggestions(
    db: DbSession = Depends(get_db),
    target_days: int = Query(14, ge=1, le=90),
    min_qty: float = Query(1, ge=0),
    limit: int = Query(50, ge=1, le=200),
    model_name: str = Query("prophet", pattern=MODEL_NAME_PATTERN),
) -> list[TransferSuggestion]:
    """
    So sanh nhu cau du bao voi ton kho that cho tung cap (cua hang, san pham)
    va goi y chuyen tu cua hang du thua sang cua hang thieu hut.

    `target_days` la muc phu vu mong muon (ngay). Cua hang co ton kho nhieu
    hon nhu cầu `target_days` ngay bi coi la du, cua hang thap hon la thieu.
    So luong goi y lay phan nho hon giua luong du va luong thieu.

    Mac dinh chi dung du bao Prophet (`model_name=prophet`) de giong voi
    giao dien Dự báo; truyen `model_name=xgboost` khi can so doi chung.
    """
    try:
        rows = db.rows(
            "sp_Transfer_SuggestAI",
            {
                "TargetDays": target_days,
                "MinQty": min_qty,
                "Limit": limit,
                "ModelName": model_name,
            },
        )
    except PyodbcError as exc:
        raise _transfer_error(exc) from exc

    results: list[TransferSuggestion] = []
    for r in rows:
        from_stock = _f(r["from_stock"])
        from_daily = _f(r["from_daily_demand"])
        from_cover = _f(r["from_days_cover"])
        to_stock = _f(r["to_stock"])
        to_daily = _f(r["to_daily_demand"])
        to_cover = _f(r["to_days_cover"])
        surplus = _f(r["surplus_qty"])
        shortage = _f(r["shortage_qty"])
        suggested = _f(r["suggested_qty"])
        unit = _display_unit(r)
        target = int(r["target_days"])
        distance = None if r.get("distance_km") is None else _f(r["distance_km"])
        urgency = (r.get("transfer_urgency") or "").upper()
        if urgency not in URGENCY_LABELS:
            urgency = (
                "CRITICAL" if to_cover < 3
                else "WARNING" if to_cover <= 7
                else "NORMAL"
            )

        from_category = (r.get("demand_category_from") or "MEDIUM").upper()
        to_category = (r.get("demand_category_to") or "MEDIUM").upper()

        numbers = {
            "unit": unit,
            "target": target,
            "from_stock": from_stock,
            "from_daily": from_daily,
            "from_cover": from_cover,
            "to_stock": to_stock,
            "to_daily": to_daily,
            "to_cover": to_cover,
            "surplus": surplus,
            "suggested": suggested,
            "distance": distance,
            "from_category": from_category,
            "to_category": to_category,
        }

        suggestion_type = (r.get("suggestion_type") or "surplus_shortage").lower()
        alert_level = r.get("alert_level")
        if suggestion_type == "yellow_alert":
            supply_mode = _yellow_supply_mode(r)
            reason = _build_yellow_reason(r, numbers, supply_mode)
            tags = _build_yellow_tags(r, urgency, numbers, supply_mode)
            priority = (
                "urgent" if urgency == "CRITICAL"
                else "high" if urgency == "WARNING"
                else "normal"
            )
        else:
            supply_mode = None
            reason = _build_reason(r, numbers)
            tags = _build_tags(r, urgency, numbers)
            priority = _priority_for_days(to_cover)

        results.append(
            TransferSuggestion(
                product_id=r["product_id"],
                product_code=r["product_code"],
                product_name=r["product_name"],
                unit=unit,
                from_store_id=r["from_store_id"],
                from_store_code=r.get("from_store_code"),
                from_store_name=r["from_store_name"],
                to_store_id=r["to_store_id"],
                to_store_code=r.get("to_store_code"),
                to_store_name=r["to_store_name"],
                from_stock=from_stock,
                from_predicted_qty=_f(r["from_predicted_qty"]),
                from_daily_demand=from_daily,
                from_days_cover=from_cover,
                to_stock=to_stock,
                to_predicted_qty=_f(r["to_predicted_qty"]),
                to_daily_demand=to_daily,
                to_days_cover=to_cover,
                demand_category_from=from_category,
                demand_category_to=to_category,
                surplus_qty=surplus,
                shortage_qty=shortage,
                suggested_qty=suggested,
                model_name=r["model_name"],
                horizon_days=int(r["horizon_days"]),
                target_days=target,
                priority=priority,
                reason=reason,
                tags=tags,
                transfer_urgency=urgency,
                urgency_label=_urgency_label(urgency),
                distance_km=distance,
                suggestion_type=suggestion_type,
                alert_level=alert_level,
                supply_mode=supply_mode,
            )
        )

    return results


@router.get("", response_model=TransferPage, summary="Danh sach yeu cau dieu chuyen")
def list_transfers(
    db: DbSession = Depends(get_db),
    status_filter: TransferStatus | None = Query(None, alias="status"),
    from_store_id: int | None = Query(None, gt=0),
    to_store_id: int | None = Query(None, gt=0),
    product_id: int | None = Query(None, gt=0),
    search: Annotated[str | None, Query(max_length=255)] = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
) -> TransferPage:
    try:
        sets = db.call(
            "sp_Transfer_List",
            {
                "Status": status_filter,
                "FromStoreId": from_store_id,
                "ToStoreId": to_store_id,
                "ProductId": product_id,
                "Search": search,
                "Page": page,
                "PageSize": page_size,
            },
        )
    except PyodbcError as exc:
        raise _transfer_error(exc) from exc

    total = int(sets[0][0]["total"]) if sets and sets[0] else 0
    items = [_to_read(row) for row in (sets[1] if len(sets) > 1 else [])]
    pages = (total + page_size - 1) // page_size
    return TransferPage(
        total=total, page=page, page_size=page_size, pages=pages, items=items
    )


@router.get("/{transfer_id}", response_model=TransferRead, summary="Chi tiet yeu cau")
def get_transfer(transfer_id: int, db: DbSession = Depends(get_db)) -> dict:
    return _get_row(db, transfer_id)


@router.post(
    "",
    response_model=TransferRead,
    status_code=status.HTTP_201_CREATED,
    summary="Tao yeu cau dieu chuyen",
    dependencies=[
        Depends(require_role(*ANY_STAFF)),
        Depends(require_permission("can_manage_transfer")),
    ],
)
def create_transfer(
    payload: TransferCreate,
    db: DbSession = Depends(get_db),
    user: CurrentUser = None,
) -> dict:
    data = payload.model_dump()
    try:
        row = db.one(
            "sp_Transfer_Create",
            {
                "FromStoreId": data["from_store_id"],
                "ToStoreId": data["to_store_id"],
                "ProductId": data["product_id"],
                "Quantity": data["quantity"],
                "ExpiryDate": data["expiry_date"],
                "Priority": data["priority"],
                "Reason": data["reason"],
                "Note": data["note"],
                "RequestedBy": (user or {}).get("user_id"),
            },
        )
    except PyodbcError as exc:
        raise _transfer_error(exc) from exc
    if row is None:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Transfer was created but could not be read back",
        )
    return _to_read(row)


@router.post(
    "/{transfer_id}/submit",
    response_model=TransferRead,
    summary="Gui yeu cau cho quan ly duyet",
    dependencies=[
        Depends(require_role(*ANY_STAFF)),
        Depends(require_permission("can_manage_transfer")),
    ],
)
def submit_transfer(
    transfer_id: int,
    db: DbSession = Depends(get_db),
    user: CurrentUser = None,
) -> dict:
    return _run_action(
        db, "sp_Transfer_Submit", transfer_id, {"UserId": (user or {}).get("user_id")}
    )


@router.post(
    "/{transfer_id}/approve",
    response_model=TransferRead,
    summary="Duyet yeu cau dieu chuyen",
    dependencies=[
        Depends(require_role(*MANAGER_ONLY)),
        Depends(require_permission("can_manage_transfer")),
    ],
)
def approve_transfer(
    transfer_id: int,
    payload: TransferDecision | None = None,
    db: DbSession = Depends(get_db),
    user: CurrentUser = None,
) -> dict:
    return _run_action(
        db,
        "sp_Transfer_Approve",
        transfer_id,
        {
            "ApprovedBy": (user or {}).get("user_id"),
            "Note": (payload.note if payload else None),
        },
    )


@router.post(
    "/{transfer_id}/reject",
    response_model=TransferRead,
    summary="Tu choi yeu cau dieu chuyen",
    dependencies=[
        Depends(require_role(*MANAGER_ONLY)),
        Depends(require_permission("can_manage_transfer")),
    ],
)
def reject_transfer(
    transfer_id: int,
    payload: TransferDecision | None = None,
    db: DbSession = Depends(get_db),
    user: CurrentUser = None,
) -> dict:
    return _run_action(
        db,
        "sp_Transfer_Reject",
        transfer_id,
        {
            "RejectedBy": (user or {}).get("user_id"),
            "Reason": (payload.note if payload else None),
        },
    )


@router.post(
    "/{transfer_id}/cancel",
    response_model=TransferRead,
    summary="Huy yeu cau dieu chuyen",
    dependencies=[
        Depends(require_role(*ANY_STAFF)),
        Depends(require_permission("can_manage_transfer")),
    ],
)
def cancel_transfer(
    transfer_id: int,
    db: DbSession = Depends(get_db),
    user: CurrentUser = None,
) -> dict:
    return _run_action(
        db, "sp_Transfer_Cancel", transfer_id, {"UserId": (user or {}).get("user_id")}
    )


@router.post(
    "/{transfer_id}/ship",
    response_model=TransferRead,
    summary="Xac nhan xuat kho, hang dang tren duong",
    dependencies=[
        Depends(require_role(*ANY_STAFF)),
        Depends(require_permission("can_manage_transfer")),
    ],
)
def ship_transfer(
    transfer_id: int,
    db: DbSession = Depends(get_db),
    user: CurrentUser = None,
) -> dict:
    return _run_action(
        db, "sp_Transfer_Ship", transfer_id, {"ShippedBy": (user or {}).get("user_id")}
    )


@router.post(
    "/{transfer_id}/complete",
    response_model=TransferRead,
    summary="Xac nhan da nhan hang, cap nhat kho hai ben",
    dependencies=[
        Depends(require_role(*ANY_STAFF)),
        Depends(require_permission("can_manage_transfer")),
    ],
)
def complete_transfer(
    transfer_id: int,
    db: DbSession = Depends(get_db),
    user: CurrentUser = None,
) -> dict:
    return _run_action(
        db, "sp_Transfer_Complete", transfer_id, {"UserId": (user or {}).get("user_id")}
    )
