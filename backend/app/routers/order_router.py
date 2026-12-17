"""
CRUD router for orders (B3 - SQL Server Stored Procedure).

All database access goes through `EXEC dbo.sp_Orders_*`. Two contracts are
owned by the procedures, not by this file:

1. `total_amount` and `total_quantity` are ordinary columns. Every procedure
   that touches a line recalculates them from `SUM(line_total)` and
   `SUM(quantity)` inside the same transaction, so the header cannot drift
   away from its lines.

2. Line edits are blocked on settled orders. `sp_Orders_Update` and
   `sp_OrderItems_*` raise 50004 for `completed` / `cancelled` orders; the
   router maps it to 409. `completed` never goes back to `pending` - that
   needs a compensating entry, not a status flip.

Prices are MOCK values: the Kaggle dataset has no price column.
"""

import io
import json
import secrets
from datetime import date, datetime, timedelta

import pandas as pd
from fastapi import (
    APIRouter,
    Depends,
    File,
    Form,
    HTTPException,
    Query,
    UploadFile,
    status,
)
from fastapi.responses import StreamingResponse
from pyodbc import Error as PyodbcError

from app.database import DbSession, get_db, map_sqlserver_error
from app.dependencies import get_current_user, require_permission, require_role
from app.schemas.order_item_schema import OrderItemRead
from app.schemas.order_schema import (
    OrderCreate,
    OrderDetail,
    OrderPage,
    OrderRead,
    OrderStatusUpdate,
    OrderUpdate,
)
from app.sp_helpers import as_bit, attach_product, attach_store

router = APIRouter(prefix="/orders", tags=["orders"])

# Orders in these states are settled and must not be edited.
LOCKED_STATUSES = {"completed", "cancelled"}

# Allowed status transitions. Anything not listed is rejected with 409.
# - pending -> completed / cancelled : the normal path.
# - cancelled -> pending            : reopen a wrongly cancelled order.
# - completed -> *                  : never. The order has been invoiced and
#   stock has already moved, so reversing it needs a compensating entry,
#   not a status flip.
# A transition to the current status is always allowed and is a no-op.
ALLOWED_TRANSITIONS = {
    "pending": {"pending", "completed", "cancelled"},
    "cancelled": {"cancelled", "pending"},
    "completed": {"completed"},
}


# --------------------------------------------------------------------------
# Helpers
# --------------------------------------------------------------------------
def _to_read(row: dict) -> dict:
    row = dict(row)
    attach_store(row)
    return row


def _fetch_lines(db: DbSession, order_id: int) -> list[dict]:
    """
    Return every line of one order, paging because `sp_OrderItems_List`
    caps `@PageSize` at 100 while an order may hold up to 500 lines.
    """
    lines: list[dict] = []
    page = 1
    while True:
        sets = db.call(
            "sp_OrderItems_List",
            {
                "OrderId": order_id,
                "ProductId": None,
                "StoreId": None,
                "MinLineTotal": None,
                "MaxLineTotal": None,
                "Page": page,
                "PageSize": 100,
            },
        )
        batch = sets[1] if len(sets) > 1 else []
        for row in batch:
            row = dict(row)
            attach_product(row)
            lines.append(row)
        total = int(sets[0][0]["total"]) if sets and sets[0] else 0
        if page * 100 >= total or not batch:
            break
        page += 1
    return lines


def _get_row_or_404(db: DbSession, order_id: int) -> dict:
    row = db.one("sp_Orders_Get", {"OrderId": order_id})
    if row is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Order {order_id} not found",
        )
    return row


def _to_detail(db: DbSession, row: dict) -> dict:
    data = _to_read(row)
    data["items"] = _fetch_lines(db, int(row["order_id"]))
    return data


def _next_order_code() -> str:
    """
    Build an order code the dialog does not have to invent.

    Seeded orders use `ORD-YYYYMMDD-S<store>`; a manual order has no store
    slot, so it gets the creation time plus four random hex characters. The
    random suffix matters: two staff members saving within the same second
    would otherwise collide on the UNIQUE index and one of them would get a
    409 for no reason of their own.
    """
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    return f"ORD-{stamp}-{secrets.token_hex(2).upper()}"


# --------------------------------------------------------------------------
# Import an order from Excel / CSV
# --------------------------------------------------------------------------
# The upload only carries the products and quantities; price and cost come
# from `products`, exactly like the create-order dialog fills them in. That
# keeps a spreadsheet from inventing prices the catalogue does not use.
ORDER_IMPORT_EXTENSIONS = {".csv", ".xlsx", ".xls"}
ORDER_IMPORT_COLUMNS = ["product_code", "quantity", "discount_percent", "expiry_date"]
# Imported purchase orders add stock straight into `inventory`. When the file
# has no expiry_date the lot expires 30 days from today (so it lands in the
# Alerts near-expiry window instead of healthy inventory).
DEFAULT_EXPIRY_DAYS = 30
MAX_ORDER_IMPORT_BYTES = 5 * 1024 * 1024
MAX_ORDER_IMPORT_ROWS = 500
MAX_ORDER_IMPORT_ERRORS = 10

XLSX_MAGIC = b"PK\x03\x04"
XLS_MAGIC = b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1"


def _blank(value) -> bool:
    """True for None, empty string, whitespace and NaN/NaT."""
    if value is None:
        return True
    if isinstance(value, str):
        return value.strip() == ""
    try:
        return bool(pd.isna(value))
    except (TypeError, ValueError):
        return False


def _as_number(value):
    """Coerce to float, or None. Accepts 10, '10', 10.0 from Excel."""
    if _blank(value):
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _parse_expiry_date(value) -> date | None:
    """
    Parse an optional expiry_date cell.

    Accepts ISO (yyyy-mm-dd), Vietnamese (dd/mm/yyyy), Excel datetime text
    such as '2027-03-15 00:00:00' and Excel serial day numbers (e.g. 46400).
    Returns None when the cell is blank so the caller can apply the 30-day
    default. Raises ValueError on malformed text.
    """
    if _blank(value):
        return None
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value

    text = str(value).strip()
    head = text.split("T")[0].split(" ")[0]
    for fmt in (
        "%Y-%m-%d",
        "%d/%m/%Y",
        "%d-%m-%Y",
        "%Y/%m/%d",
        "%d.%m.%Y",
    ):
        try:
            return datetime.strptime(head, fmt).date()
        except ValueError:
            continue

    try:
        serial = float(text)
    except (TypeError, ValueError):
        serial = None
    if serial is not None and 1 <= serial <= 100000:
        # Excel's 1900 date system (with the well-known 1900 leap bug).
        return (datetime(1899, 12, 30) + timedelta(days=serial)).date()
    raise ValueError(f"invalid expiry date: {value!r}")


def _read_order_file(upload: UploadFile) -> pd.DataFrame:
    """
    Decode the upload into a DataFrame.

    Wrong extension, empty body, oversized file and bytes that do not match
    the extension are all client mistakes, so they return 400 with a
    Vietnamese message instead of a raw pandas traceback.
    """
    name = upload.filename or ""
    suffix = ("." + name.rsplit(".", 1)[-1].lower()) if "." in name else ""

    if suffix not in ORDER_IMPORT_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=(
                f"Định dạng file '{suffix or name}' không được hỗ trợ. "
                "Chỉ nhận file .xlsx, .xls hoặc .csv."
            ),
        )

    raw = upload.file.read(MAX_ORDER_IMPORT_BYTES + 1)
    if len(raw) > MAX_ORDER_IMPORT_BYTES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=(
                "File quá lớn. Kích thước tối đa là "
                f"{MAX_ORDER_IMPORT_BYTES // (1024 * 1024)} MB."
            ),
        )
    if not raw:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="File tải lên đang rỗng.",
        )

    # Catching a renamed spreadsheet here turns an obscure UnicodeDecodeError
    # into a message the user can act on.
    if suffix == ".csv" and raw.startswith(XLSX_MAGIC):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=(
                "File có đuôi .csv nhưng nội dung là Excel. "
                "Hãy đổi tên thành .xlsx hoặc lưu lại đúng định dạng CSV."
            ),
        )
    if suffix == ".xlsx" and not raw.startswith(XLSX_MAGIC):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="File có đuôi .xlsx nhưng không phải bảng tính Excel.",
        )
    if suffix == ".xls" and not raw.startswith(XLS_MAGIC):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=(
                "File có đuôi .xls nhưng không phải bảng tính Excel 97-2003. "
                "Hãy lưu lại thành .xlsx."
            ),
        )

    try:
        if suffix == ".csv":
            try:
                frame = pd.read_csv(
                    io.BytesIO(raw),
                    dtype=str,
                    keep_default_na=False,
                    encoding="utf-8-sig",
                )
            except UnicodeDecodeError:
                # Excel on a Vietnamese Windows saves CSV as cp1258 by
                # default; retry with that before giving up.
                frame = pd.read_csv(
                    io.BytesIO(raw),
                    dtype=str,
                    keep_default_na=False,
                    encoding="cp1258",
                )
        else:
            frame = pd.read_excel(io.BytesIO(raw), dtype=str)
    except ImportError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=(
                "Máy chủ thiếu thư viện đọc file .xls. "
                "Hãy lưu file thành .xlsx hoặc .csv rồi tải lại."
            ),
        ) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Không đọc được nội dung file: {exc}",
        ) from exc

    if frame.empty:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="File chỉ có dòng tiêu đề, không có dòng dữ liệu nào.",
        )
    if len(frame) > MAX_ORDER_IMPORT_ROWS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=(
                f"File có {len(frame)} dòng, vượt quá giới hạn "
                f"{MAX_ORDER_IMPORT_ROWS} dòng cho một đơn hàng."
            ),
        )

    # Strip header whitespace and normalise 'Product Code' to product_code,
    # so a hand-made spreadsheet is not rejected over capitalisation.
    frame.columns = [
        str(column).strip().lower().replace(" ", "_") for column in frame.columns
    ]
    return frame


def _check_order_columns(frame: pd.DataFrame) -> None:
    has_code = "product_code" in frame.columns
    has_id = "product_id" in frame.columns
    missing = []
    if not has_code and not has_id:
        missing.append("product_code (hoặc product_id)")
    if "quantity" not in frame.columns:
        missing.append("quantity")

    if missing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=(
                "File thiếu cột bắt buộc: "
                + ", ".join(missing)
                + ". Các cột 'discount_percent' (mặc định 0%) và "
                "'expiry_date' (mặc định 30 ngày) là tuỳ chọn."
            ),
        )


def _products_by_code(db: DbSession) -> dict[str, dict]:
    """Load every product once, keyed by upper-cased product_code."""
    by_code: dict[str, dict] = {}
    page = 1
    while True:
        sets = db.call(
            "sp_Products_List",
            {
                "Search": None,
                "CategoryId": None,
                "IsActive": None,
                "Page": page,
                "PageSize": 100,
            },
        )
        rows = sets[1] if len(sets) > 1 else []
        for row in rows:
            row = dict(row)
            by_code[str(row["product_code"]).strip().upper()] = row
        total = int(sets[0][0]["total"]) if sets and sets[0] else 0
        if not rows or page * 100 >= total:
            break
        page += 1
    return by_code


def _items_from_frame(frame: pd.DataFrame, products: dict[str, dict]) -> list[dict]:
    """
    Turn every row into one order line, or collect a Vietnamese error.

    Prices are taken from the catalogue, never from the file: the dialog does
    the same, so an imported order totals the same as one typed by hand.
    """
    items: list[dict] = []
    errors: list[str] = []
    seen: dict[int, int] = {}
    by_id = {int(row["product_id"]): row for row in products.values()}
    default_expiry = date.today() + timedelta(days=DEFAULT_EXPIRY_DAYS)

    for offset, (_, row) in enumerate(frame.iterrows()):
        # Excel row 1 is the header, so the first data row is row 2 - the
        # number the user sees in their spreadsheet.
        row_number = offset + 2

        code = "" if _blank(row.get("product_code")) else str(
            row.get("product_code")
        ).strip()
        product = None
        if code:
            product = products.get(code.upper())
            if product is None:
                errors.append(
                    f"Dòng {row_number}: mã sản phẩm '{code}' không tồn tại "
                    "trong hệ thống."
                )
                continue
        else:
            raw_id = row.get("product_id")
            try:
                product_id = int(float(raw_id))
            except (TypeError, ValueError):
                errors.append(
                    f"Dòng {row_number}: thiếu 'product_code' (hoặc "
                    "'product_id' không hợp lệ)."
                )
                continue
            product = by_id.get(product_id)
            if product is None:
                errors.append(
                    f"Dòng {row_number}: product_id {product_id} không tồn "
                    "tại trong hệ thống."
                )
                continue

        product_id = int(product["product_id"])
        label = code or str(product_id)

        if not bool(product.get("is_active", True)):
            errors.append(
                f"Dòng {row_number}: sản phẩm '{label}' đã ngừng kinh doanh."
            )
            continue

        quantity = _as_number(row.get("quantity"))
        if quantity is None or quantity <= 0:
            errors.append(
                f"Dòng {row_number}: số lượng phải là số lớn hơn 0."
            )
            continue

        discount = (
            0.0
            if _blank(row.get("discount_percent"))
            else _as_number(row.get("discount_percent"))
        )
        if discount is None or not 0 <= discount <= 100:
            errors.append(
                f"Dòng {row_number}: giảm giá phải nằm trong khoảng 0–100%."
            )
            continue

        try:
            expiry = _parse_expiry_date(row.get("expiry_date"))
        except ValueError:
            errors.append(
                f"Dòng {row_number}: hạn sử dụng '{row.get('expiry_date')}' "
                "không hợp lệ (dùng yyyy-mm-dd hoặc dd/mm/yyyy)."
            )
            continue
        expiry = expiry or default_expiry

        if product_id in seen:
            errors.append(
                f"Dòng {row_number}: sản phẩm '{label}' bị lặp lại "
                f"(đã có ở dòng {seen[product_id]}). Vui lòng gộp thành "
                "một dòng."
            )
            continue
        seen[product_id] = row_number

        items.append(
            {
                "product_id": product_id,
                "quantity": quantity,
                "unit_price": float(product.get("selling_price") or 0),
                "unit_cost": (
                    None
                    if product.get("unit_cost") is None
                    else float(product["unit_cost"])
                ),
                "discount_percent": discount,
                # Also forwarded to the inventory-receive procedure below.
                "expiry_date": expiry.isoformat(),
            }
        )

    if errors:
        shown = errors[:MAX_ORDER_IMPORT_ERRORS]
        detail = " ".join(shown)
        if len(errors) > len(shown):
            detail += f" (còn {len(errors) - len(shown)} lỗi khác)"
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=detail)

    return items


@router.get(
    "/import-template",
    summary="Download the CSV template for importing an order",
)
def download_order_import_template(db: DbSession = Depends(get_db)) -> StreamingResponse:
    """
    Return a ready-to-fill CSV with real product codes.

    Real codes beat placeholders: the user can open the file and upload it
    back unchanged to see the feature work.
    """
    try:
        sets = db.call(
            "sp_Products_List",
            {
                "Search": None,
                "CategoryId": None,
                "IsActive": as_bit(True),
                "Page": 1,
                "PageSize": 3,
            },
        )
    except PyodbcError as exc:
        raise map_sqlserver_error(exc) from exc

    rows = sets[1] if len(sets) > 1 else []
    sample_expiry = (date.today() + timedelta(days=90)).isoformat()
    sample = [
        {
            "product_code": row["product_code"],
            "quantity": 10,
            "discount_percent": 0,
            "expiry_date": sample_expiry,
        }
        for row in rows[:2]
    ]
    if not sample:
        sample = [
            {
                "product_code": "SP0001",
                "quantity": 10,
                "discount_percent": 0,
                "expiry_date": sample_expiry,
            }
        ]

    payload = pd.DataFrame(
        sample, columns=ORDER_IMPORT_COLUMNS
    ).to_csv(index=False).encode("utf-8-sig")
    return StreamingResponse(
        io.BytesIO(payload),
        media_type="text/csv; charset=utf-8",
        headers={
            "Content-Disposition": 'attachment; filename="mau_tao_don_hang.csv"'
        },
    )


@router.post(
    "/import-excel",
    response_model=OrderDetail,
    status_code=status.HTTP_201_CREATED,
    summary="Create an order from an uploaded Excel/CSV file",
    dependencies=[
        Depends(require_role("owner", "manager", "staff")),
        Depends(require_permission("can_manage_order")),
    ],
)
def import_order_from_file(
    file: UploadFile = File(..., description="Excel (.xlsx/.xls) or CSV file"),
    store_id: int = Form(..., gt=0),
    customer_name: str | None = Form(None),
    db: DbSession = Depends(get_db),
    current: dict = Depends(get_current_user),
) -> dict:
    """
    Create one purchase order from a spreadsheet and add its stock to inventory.

    The file lists products, quantities and an optional expiry_date. Prices
    and costs are read from `products`, the rows are validated in memory, then
    `sp_Orders_Create` writes the purchase order and its lines. Finally
    `sp_Inventory_ReceiveFromOrder` merges each line into `inventory` (same
    store/product/expiry lot is summed, otherwise a new lot is created) and
    writes an `import` transaction row.
    """
    try:
        try:
            store = db.one("sp_Stores_Get", {"StoreId": store_id})
        except PyodbcError:
            # `sp_Stores_Get` raises 50001 for a missing id; the form field
            # is client input, so report it as 400 in Vietnamese rather than
            # letting the procedure's "Store not found" surface as a 404.
            store = None
        if store is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Cửa hàng #{store_id} không tồn tại.",
            )

        frame = _read_order_file(file)
        _check_order_columns(frame)
        products = _products_by_code(db)
        items = _items_from_frame(frame, products)

        order_code = _next_order_code()
        note = f"Nhập từ file {file.filename}" if file.filename else None
        row = db.one(
            "sp_Orders_Create",
            {
                "OrderCode": order_code,
                "StoreId": store_id,
                "OrderType": "purchase",
                "OrderDate": None,
                "Status": "pending",
                "PaymentMethod": None,
                "CustomerName": (customer_name or "").strip() or None,
                "UserId": current["user_id"],
                "Note": note[:2000] if note else None,
                "ItemsJson": json.dumps(items),
            },
        )
        if row is None:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Đã tạo đơn hàng nhưng không đọc lại được dữ liệu.",
            )

        order_id = int(row["order_id"])
        stock_items = [
            {
                "product_id": item["product_id"],
                "quantity": item["quantity"],
                "expiry_date": item["expiry_date"],
                "unit_cost": item["unit_cost"],
                "batch_code": order_code[:50],
            }
            for item in items
        ]
        try:
            db.call(
                "sp_Inventory_ReceiveFromOrder",
                {
                    "OrderId": order_id,
                    "StoreId": store_id,
                    "UserId": current["user_id"],
                    "ReferenceType": "import_excel",
                    "ItemsJson": json.dumps(stock_items),
                },
            )
        except PyodbcError:
            # Do not leave a purchase order without its stock: remove the
            # pending order and let the mapped error reach the client.
            try:
                db.call("sp_Orders_Delete", {"OrderId": order_id})
            except PyodbcError:
                pass
            raise

        # Newly imported lots may expire within 30 days; keep the Alerts page
        # complete without failing the import if this best-effort step fails.
        try:
            db.call("sp_Alerts_SyncExpiry", {"WarningDays": 30})
        except PyodbcError:
            pass

        return _to_detail(db, row)
    except HTTPException:
        raise
    except PyodbcError as exc:
        raise map_sqlserver_error(exc) from exc


# --------------------------------------------------------------------------
# Read endpoints
# --------------------------------------------------------------------------
@router.get("", response_model=OrderPage, summary="List orders with pagination")
def list_orders(
    db: DbSession = Depends(get_db),
    page: int = Query(1, ge=1, description="Page number, starting at 1"),
    page_size: int = Query(20, ge=1, le=100, description="Rows per page, max 100"),
    store_id: int | None = Query(None, gt=0),
    order_type: str | None = Query(None, pattern="^(sale|purchase)$"),
    status_filter: str | None = Query(
        None, alias="status", pattern="^(pending|completed|cancelled)$",
        description="Filter by order state",
    ),
    from_date=None,
    to_date=None,
    order_id: int | None = Query(None, gt=0, description="Filter by exact order_id"),
) -> OrderPage:
    """
    Return a paginated order list, newest first.

    Ordered by `order_date DESC` with `order_id DESC` as the tie-break so
    pagination cannot skip or repeat rows when many orders share a timestamp.
    """
    try:
        sets = db.call(
            "sp_Orders_List",
            {
                "StoreId": store_id,
                "OrderType": order_type,
                "Status": status_filter,
                "FromDate": from_date,
                "ToDate": to_date,
                "OrderId": order_id,
                "Page": page,
                "PageSize": page_size,
            },
        )
    except PyodbcError as exc:
        raise map_sqlserver_error(exc) from exc

    total = int(sets[0][0]["total"]) if sets and sets[0] else 0
    items = [_to_read(row) for row in (sets[1] if len(sets) > 1 else [])]
    pages = (total + page_size - 1) // page_size
    return OrderPage(
        total=total, page=page, page_size=page_size, pages=pages, items=items
    )


@router.get(
    "/{order_id}", response_model=OrderDetail, summary="Get one order with its lines"
)
def get_order(order_id: int, db: DbSession = Depends(get_db)) -> dict:
    try:
        row = _get_row_or_404(db, order_id)
        return _to_detail(db, row)
    except PyodbcError as exc:
        raise map_sqlserver_error(exc) from exc


@router.get(
    "/{order_id}/items",
    response_model=list[OrderItemRead],
    summary="List the lines of one order",
)
def list_order_items(order_id: int, db: DbSession = Depends(get_db)) -> list[dict]:
    try:
        _get_row_or_404(db, order_id)
        return _fetch_lines(db, order_id)
    except PyodbcError as exc:
        raise map_sqlserver_error(exc) from exc


# --------------------------------------------------------------------------
# Write endpoints
# --------------------------------------------------------------------------
@router.post(
    "", response_model=OrderDetail, status_code=status.HTTP_201_CREATED,
    summary="Create an order together with its lines",
    dependencies=[
        Depends(require_role("owner", "manager", "staff")),
        Depends(require_permission("can_manage_order")),
    ],
)
def create_order(
    payload: OrderCreate,
    db: DbSession = Depends(get_db),
    current: dict = Depends(get_current_user),
) -> dict:
    """
    Insert an order and its lines in one transaction.

    `sp_Orders_Create` validates store, user and every product, inserts the
    lines, then recomputes the header totals. If any line is rejected the
    whole transaction rolls back - an order holding half its lines would
    leave the counters disagreeing with the lines that do exist.

    `order_code` is generated here when the client omits it, and `user_id`
    defaults to the caller so every manual order records who rang it up.
    """
    items_json = json.dumps(
        [
            {
                "product_id": line.product_id,
                "quantity": line.quantity,
                "unit_price": line.unit_price,
                "unit_cost": line.unit_cost,
                "discount_percent": line.discount_percent,
            }
            for line in payload.items
        ]
    )
    try:
        row = db.one(
            "sp_Orders_Create",
            {
                "OrderCode": payload.order_code or _next_order_code(),
                "StoreId": payload.store_id,
                "OrderType": payload.order_type,
                "OrderDate": payload.order_date,
                "Status": payload.status,
                "PaymentMethod": payload.payment_method,
                "CustomerName": payload.customer_name,
                "UserId": payload.user_id or current["user_id"],
                "Note": payload.note,
                "ItemsJson": items_json,
            },
        )
        if row is None:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Order was created but could not be read back",
            )
        return _to_detail(db, row)
    except HTTPException:
        raise
    except PyodbcError as exc:
        raise map_sqlserver_error(exc) from exc


@router.put(
    "/{order_id}", response_model=OrderRead, summary="Update an order",
    dependencies=[
        Depends(require_role("owner", "manager", "staff")),
        Depends(require_permission("can_manage_order")),
    ],
)
def update_order(
    order_id: int, payload: OrderUpdate, db: DbSession = Depends(get_db)
) -> dict:
    """
    Partially update an order header.

    Refuses to touch `completed` or `cancelled` orders. Status has its own
    endpoint so the transition rules live in one place.
    """
    try:
        current = _get_row_or_404(db, order_id)
        if current["status"] in LOCKED_STATUSES:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=(
                    f"Order {order_id} is {current['status']} and can no "
                    "longer be edited. Only pending orders are editable."
                ),
            )

        merged = {**current, **payload.model_dump(exclude_unset=True)}
        row = db.one(
            "sp_Orders_Update",
            {
                "OrderId": order_id,
                "OrderCode": merged["order_code"],
                "StoreId": merged["store_id"],
                "OrderType": merged["order_type"],
                "OrderDate": merged["order_date"],
                "PaymentMethod": merged["payment_method"],
                "CustomerName": merged["customer_name"],
                "UserId": merged["user_id"],
                "Note": merged["note"],
            },
        )
        return _to_read(row)
    except HTTPException:
        raise
    except PyodbcError as exc:
        raise map_sqlserver_error(exc) from exc


@router.put(
    "/{order_id}/status", response_model=OrderRead,
    summary="Change the status of an order",
    dependencies=[
        Depends(require_role("owner", "manager", "staff")),
        Depends(require_permission("can_manage_order")),
    ],
)
def update_order_status(
    order_id: int,
    payload: OrderStatusUpdate,
    db: DbSession = Depends(get_db),
    current: dict = Depends(get_current_user),
) -> dict:
    """
    Move an order through its lifecycle.

    Setting the status an order already has is accepted and does nothing.
    A transition outside `ALLOWED_TRANSITIONS` returns 409 before the
    procedure is called, so the client gets a message naming the states.

    Completing a `purchase` order also receives its lines into `inventory`
    (migration 028). Orders imported from a spreadsheet already received
    their stock at creation, so the procedure skips them instead of adding
    the quantities twice.
    """
    try:
        existing = _get_row_or_404(db, order_id)
        allowed = ALLOWED_TRANSITIONS[existing["status"]]
        if payload.status not in allowed:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=(
                    f"Cannot move an order from {existing['status']} to "
                    f"{payload.status}. Allowed from {existing['status']}: "
                    f"{sorted(allowed)}"
                ),
            )
        row = db.one(
            "sp_Orders_UpdateStatus",
            {
                "OrderId": order_id,
                "Status": payload.status,
                "UserId": current["user_id"],
            },
        )
        # A just-received purchase lot expires in 30 days, so it belongs on the
        # Alerts page. Best-effort: the stock movement is already committed and
        # must not be rolled back by a failed alert sync.
        if payload.status == "completed" and existing["order_type"] == "purchase":
            try:
                db.call("sp_Alerts_SyncExpiry", {"WarningDays": 30})
            except PyodbcError:
                pass
        return _to_read(row)
    except HTTPException:
        raise
    except PyodbcError as exc:
        raise map_sqlserver_error(exc) from exc


@router.delete(
    "/{order_id}", status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete an order",
    dependencies=[
        Depends(require_role("owner", "manager", "staff")),
        Depends(require_permission("can_manage_order")),
    ],
)
def delete_order(order_id: int, db: DbSession = Depends(get_db)) -> None:
    """
    Delete an order and all of its lines in one transaction.

    `sp_Orders_Delete` removes the line items first, then the header, so a
    caller never has to know the child rows exist. Both statements run inside
    the procedure's transaction: either the whole order disappears or none of
    it does.
    """
    try:
        db.call("sp_Orders_Delete", {"OrderId": order_id})
    except PyodbcError as exc:
        raise map_sqlserver_error(exc) from exc
    return None
