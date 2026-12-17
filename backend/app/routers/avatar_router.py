"""
Avatar upload and delivery.

Why a separate router: `user_router` is wrapped in
`Depends(require_role("owner"))`, so every endpoint there is owner-only.
Changing your OWN avatar is a staff action, so it cannot live there. This
router only requires a valid token and decides per request whose avatar may
be written:

    * your own account      -> always allowed
    * somebody else's       -> only owner / manager

Storage: the image is written to `backend/static/avatars/` and served back
through `GET /api/v1/avatars/file/{filename}`. Going through an API route
instead of a static mount keeps the frontend on one origin: Vite proxies
`/api` to the backend, so no extra proxy rule (and no CORS) is needed for the
image either.

The database stores a KEY, not a URL: `upload:u3-<hex>.jpg`. Vite hashes
bundled asset names on every build, so storing a build path would break after
the next deployment. `frontend/src/utils/avatar.js` maps the `upload:` prefix
to the file route above.

Validation is done on the bytes, not only on the file name: a `.png` that is
actually a JPEG (or a renamed text file) is rejected instead of being stored.
"""

import logging
import re
import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from fastapi.responses import FileResponse
from pyodbc import Error as PyodbcError
from starlette.concurrency import run_in_threadpool

from app.config import BACKEND_DIR
from app.database import DbSession, get_db, map_sqlserver_error
from app.dependencies import CurrentUser
from app.routers.user_router import _get_row_or_404, _save_row
from app.schemas.auth_schema import UserRead

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/avatars", tags=["avatars"])

AVATAR_DIR = BACKEND_DIR / "static" / "avatars"
AVATAR_DIR.mkdir(parents=True, exist_ok=True)

# 2 MB: enough for a 512 px head shot, small enough that the upload stays
# instant on a phone connection.
MAX_AVATAR_BYTES = 2 * 1024 * 1024

# Extension -> the single extension we write to disk. `.jpeg` is normalised
# to `.jpg` so the file route only has to know three suffixes.
ALLOWED_EXTENSIONS = {".jpg": ".jpg", ".jpeg": ".jpg", ".png": ".png", ".webp": ".webp"}

# A name produced by this router, and nothing else. This is the guard that
# keeps `GET /file/..%2F..%2Fapp%2Fconfig.py` from reading arbitrary files.
SAFE_FILENAME = re.compile(r"^u\d+-[a-f0-9]{12}\.(?:jpg|png|webp)$")

UPLOAD_KEY_PREFIX = "upload:"

MANAGER_ROLES = ("owner", "manager")

TOO_LARGE_MESSAGE = "Ảnh vượt quá 2 MB. Vui lòng chọn ảnh nhỏ hơn."
BAD_TYPE_MESSAGE = "Chỉ nhận ảnh JPG, PNG hoặc WEBP."
MISMATCH_MESSAGE = "Phần mở rộng của file không khớp với nội dung ảnh."
FORBIDDEN_MESSAGE = (
    "Chỉ chủ sở hữu hoặc quản lý mới đổi được ảnh đại diện của người khác."
)


def _sniff_image_extension(blob: bytes) -> str | None:
    """Identify the real format from the first bytes, ignoring the name."""
    if blob.startswith(b"\xff\xd8\xff"):
        return ".jpg"
    if blob.startswith(b"\x89PNG\r\n\x1a\n"):
        return ".png"
    if len(blob) >= 12 and blob[:4] == b"RIFF" and blob[8:12] == b"WEBP":
        return ".webp"
    return None


async def _read_limited(upload: UploadFile) -> bytes:
    """
    Read the upload while enforcing the size cap.

    `await upload.read()` would pull the whole request body into memory first,
    so a 500 MB "avatar" would be accepted before the size check ran. Reading
    in 64 KB slices lets the request fail at 2 MB + 1 byte.
    """
    chunks: list[bytes] = []
    total = 0
    while True:
        chunk = await upload.read(64 * 1024)
        if not chunk:
            break
        total += len(chunk)
        if total > MAX_AVATAR_BYTES:
            raise HTTPException(
                status_code=413,
                detail=TOO_LARGE_MESSAGE,
            )
        chunks.append(chunk)
    return b"".join(chunks)


def _declared_extension(filename: str | None) -> str:
    suffix = Path(filename or "").suffix.lower()
    if suffix not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail=BAD_TYPE_MESSAGE
        )
    return ALLOWED_EXTENSIONS[suffix]


def _assert_may_edit(current: dict, user_id: int) -> None:
    if user_id == current["user_id"]:
        return
    if current.get("role") in MANAGER_ROLES:
        return
    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN, detail=FORBIDDEN_MESSAGE
    )


def _delete_uploaded_file(key: str | None) -> None:
    """Best-effort removal of the file behind a previous `upload:` key."""
    if not key or not key.startswith(UPLOAD_KEY_PREFIX):
        return
    name = key[len(UPLOAD_KEY_PREFIX) :]
    if not SAFE_FILENAME.match(name):
        return
    try:
        (AVATAR_DIR / name).unlink(missing_ok=True)
    except OSError as exc:  # pragma: no cover - Windows file lock
        logger.warning("Could not delete old avatar %s: %s", name, exc)


async def _store_avatar(
    db: DbSession, user_id: int, upload: UploadFile
) -> dict:
    """
    Validate, write the file, then point `users.avatar_url` at it.

    Order matters: the file is written first and the row second, so a failed
    database write is followed by deleting the orphan file. The reverse order
    would leave the row pointing at a file that never landed.
    """
    declared = _declared_extension(upload.filename)
    blob = await _read_limited(upload)

    if not blob:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="File ảnh rỗng."
        )

    sniffed = _sniff_image_extension(blob)
    if sniffed is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail=BAD_TYPE_MESSAGE
        )
    if sniffed != declared:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail=MISMATCH_MESSAGE
        )

    existing = _get_row_or_404(db, user_id)

    name = f"u{user_id}-{uuid.uuid4().hex[:12]}{sniffed}"
    target = AVATAR_DIR / name
    await run_in_threadpool(target.write_bytes, blob)

    try:
        updated = _save_row(
            db, user_id, {**existing, "avatar_url": f"{UPLOAD_KEY_PREFIX}{name}"}
        )
    except Exception:
        # The row still points at the old image, so the new file is garbage.
        await run_in_threadpool(target.unlink, True)
        raise

    if updated is None:  # pragma: no cover - defensive
        await run_in_threadpool(target.unlink, True)
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User {user_id} not found",
        )

    _delete_uploaded_file(existing.get("avatar_url"))
    return updated


@router.post(
    "/me",
    response_model=UserRead,
    summary="Upload my avatar",
)
async def upload_my_avatar(
    current: CurrentUser,
    file: UploadFile = File(...),
    db: DbSession = Depends(get_db),
) -> dict:
    """
    Replace the caller's avatar.

    Any signed-in account may do this for itself; that is the whole point of
    the screen being reachable from the header instead of the owner-only user
    management page.
    """
    try:
        return await _store_avatar(db, current["user_id"], file)
    except HTTPException:
        raise
    except PyodbcError as exc:
        raise map_sqlserver_error(exc) from exc


@router.post(
    "/{user_id}",
    response_model=UserRead,
    summary="Upload an avatar for another account",
)
async def upload_user_avatar(
    user_id: int,
    current: CurrentUser,
    file: UploadFile = File(...),
    db: DbSession = Depends(get_db),
) -> dict:
    """
    Same upload, addressed to a specific account.

    Owner and manager may retouch a colleague's picture; everybody else gets
    403 for any id but their own. The API is the trust boundary, so the check
    lives here even though the current UI only offers the self-service path.
    """
    _assert_may_edit(current, user_id)
    try:
        return await _store_avatar(db, user_id, file)
    except HTTPException:
        raise
    except PyodbcError as exc:
        raise map_sqlserver_error(exc) from exc


@router.get(
    "/file/{filename}",
    response_class=FileResponse,
    summary="Serve an uploaded avatar",
)
def get_avatar_file(filename: str) -> FileResponse:
    """
    Return the stored image.

    Deliberately unauthenticated: an `<img src>` cannot send an Authorization
    header, and the pictures are not sensitive. The file name is checked
    against the exact pattern this router generates, so a crafted path cannot
    escape `AVATAR_DIR`.
    """
    if not SAFE_FILENAME.match(filename):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Avatar not found"
        )

    path = AVATAR_DIR / filename
    if not path.is_file():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Avatar not found"
        )

    return FileResponse(path)
