"""
Set real bcrypt passwords for the three seeded users (SQL Server).

The seeded rows carry the literal string 'PLACEHOLDER_NOT_A_REAL_HASH' in
`password_hash`, which no password can ever match. This script replaces
them with real bcrypt hashes.

Every write goes through the stored procedures, as the project rule
requires: read the row with `sp_Users_GetByUsername`, merge the new hash,
then save it with `sp_Users_Update`.

Development credentials only - they are printed to stdout so you know what
they are, and they must not survive into a deployed database.

Usage (from the repository root):
    python scripts/reset_user_passwords.py
"""

import sys
from pathlib import Path

import pyodbc

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))

from app.config import settings  # noqa: E402
from app.security import hash_password  # noqa: E402

# username -> development password
DEV_PASSWORDS = {
    "owner": "Owner@2026",
    "manager": "Manager@2026",
    "staff": "Staff@2026",
}


def connect() -> pyodbc.Connection:
    conn_str = (
        f"DRIVER={{{settings.DB_DRIVER}}};"
        f"SERVER={settings.DB_HOST};"
        f"DATABASE={settings.DB_NAME};"
        f"UID={settings.DB_USER};"
        f"PWD={settings.DB_PASSWORD};"
        "TrustServerCertificate=yes;"
    )
    return pyodbc.connect(conn_str, autocommit=True, timeout=30)


def fetch_user(cur: pyodbc.Cursor, username: str) -> dict | None:
    cur.execute("EXEC dbo.sp_Users_GetByUsername @Username = ?", username)
    columns = [column[0] for column in cur.description]
    row = cur.fetchone()
    while cur.nextset():
        pass
    return dict(zip(columns, row)) if row else None


def save_password(cur: pyodbc.Cursor, row: dict, password_hash: str) -> None:
    cur.execute(
        "EXEC dbo.sp_Users_Update "
        "@UserId = ?, @Username = ?, @Email = ?, @PasswordHash = ?, "
        "@FullName = ?, @Role = ?, @StoreId = ?, @IsActive = ?, "
        "@AvatarUrl = ?, @CanEditProduct = ?, @CanDeleteProduct = ?, "
        "@CanViewReport = ?, @CanManageInventory = ?, @CanManageOrder = ?, "
        "@CanManageTransfer = ?, @CanManageUser = ?",
        row["user_id"],
        row["username"],
        row.get("email"),
        password_hash,
        row["full_name"],
        row["role"],
        row.get("store_id"),
        row["is_active"],
        row.get("avatar_url"),
        row["can_edit_product"],
        row["can_delete_product"],
        row["can_view_report"],
        row["can_manage_inventory"],
        row["can_manage_order"],
        row["can_manage_transfer"],
        row["can_manage_user"],
    )
    while cur.nextset():
        pass


def main() -> int:
    conn = connect()
    cur = conn.cursor()

    for username, password in DEV_PASSWORDS.items():
        row = fetch_user(cur, username)
        if row is None:
            print(f"  [SKIP] no user named {username!r}")
            continue
        save_password(cur, row, hash_password(password))
        print(f"  user_id={row['user_id']:<3} role={row['role']:<8} username={username}")

    cur.execute(
        "EXEC dbo.sp_Users_List @Page = 1, @PageSize = 50"
    )
    columns = [column[0] for column in cur.description]
    print("\nVerification:")
    for values in cur.fetchall():
        row = dict(zip(columns, values))
        print(
            f"  {row['username']:<8} hash_len={len(row['password_hash'])} "
            f"prefix={row['password_hash'][:4]}"
        )
    while cur.nextset():
        pass

    cur.close()
    conn.close()

    print("\nDevelopment passwords:")
    for username, password in DEV_PASSWORDS.items():
        print(f"  {username:<8} / {password}")
    print("\nThese are development credentials - rotate them for any real "
          "deployment.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
