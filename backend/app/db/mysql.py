"""
MySQL Authentication & User Repository for CivicResolve.
Handles connections via PyMySQL with DictCursor, `users` table initialization,
seeding Admin & Department Officer accounts, and parameterized user CRUD queries.
"""

import os
import re
import logging
from pathlib import Path
from typing import Optional, List, Dict, Any, Mapping

import pymysql
from pymysql.cursors import DictCursor
from dotenv import load_dotenv
from fastapi import HTTPException

from app.schemas.all_schemas import User
from app.data.seed_credentials import ADMIN_SEED, CITIZEN_SEEDS, OFFICER_SEEDS
from app.services.auth_service import hash_password

logger = logging.getLogger("civicresolve.mysql")

_BACKEND_DIR = Path(__file__).resolve().parents[2]
_ENV_PATH = _BACKEND_DIR / ".env"

USERS_TABLE_DDL = """
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_code VARCHAR(32) NULL UNIQUE,
    full_name VARCHAR(150) NOT NULL,
    email VARCHAR(255) NOT NULL UNIQUE,
    phone VARCHAR(30) NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    role ENUM('citizen', 'officer', 'admin') NOT NULL DEFAULT 'citizen',
    department VARCHAR(64) NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_users_role (role),
    INDEX idx_users_department (department)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
"""


def _get_mysql_config() -> Dict[str, Any]:
    if _ENV_PATH.exists():
        load_dotenv(dotenv_path=_ENV_PATH, override=False)
    return {
        "host": os.getenv("MYSQL_HOST", "localhost"),
        "port": int(os.getenv("MYSQL_PORT", "3306")),
        "user": os.getenv("MYSQL_USER", "root"),
        "password": os.getenv("MYSQL_PASSWORD", ""),
        "database": os.getenv("MYSQL_DATABASE", "civicresolve_auth"),
    }


def _connect(include_db: bool = True) -> pymysql.connections.Connection:
    cfg = _get_mysql_config()
    try:
        if include_db:
            return pymysql.connect(
                host=str(cfg["host"]),
                port=int(cfg["port"]),
                user=str(cfg["user"]),
                password=str(cfg["password"]),
                database=str(cfg["database"]),
                charset="utf8mb4",
                cursorclass=DictCursor,
                connect_timeout=5,
                autocommit=False,
            )
        return pymysql.connect(
            host=str(cfg["host"]),
            port=int(cfg["port"]),
            user=str(cfg["user"]),
            password=str(cfg["password"]),
            charset="utf8mb4",
            cursorclass=DictCursor,
            connect_timeout=5,
            autocommit=False,
        )
    except pymysql.MySQLError as exc:
        logger.error("MySQL connection failed: %s", exc)
        raise HTTPException(
            status_code=503,
            detail=(
                "MySQL authentication database unavailable. "
                "Verify MYSQL_HOST, MYSQL_PORT, MYSQL_USER, MYSQL_PASSWORD, and MYSQL_DATABASE in backend/.env."
            ),
        ) from exc


def _row_to_user(row: Mapping[str, Any]) -> User:
    role_upper = str(row["role"]).upper()
    # Citizens expose their MySQL numeric primary key string (e.g., "16") or seeded user_code if present;
    # Officers/Admin use user_code (e.g., "O1", "U_ADMIN") when set so existing department assignments match cleanly.
    user_code = row.get("user_code")
    external_id = str(user_code) if user_code else str(row["id"])
    return User(
        id=external_id,
        mysql_id=int(row["id"]),
        name=str(row["full_name"]),
        email=str(row["email"]),
        phone=str(row["phone"]) if row.get("phone") else None,
        role=role_upper,
        department_id=str(row["department"]) if row.get("department") else None,
        password_hash=str(row["password_hash"]) if row.get("password_hash") else None,
    )


def init_mysql_schema_and_seed() -> Dict[str, Any]:
    """Ensure MySQL database & `users` table exist, and seed Admin, Officers, and demo Citizen."""
    cfg = _get_mysql_config()
    db_name = str(cfg["database"])
    if not re.fullmatch(r"[A-Za-z0-9_]{1,64}", db_name):
        raise ValueError("Invalid MYSQL_DATABASE identifier configured in environment.")

    conn_srv = _connect(include_db=False)
    try:
        with conn_srv.cursor(DictCursor) as cur:
            cur.execute(
                f"CREATE DATABASE IF NOT EXISTS `{db_name}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
            )
        conn_srv.commit()
    finally:
        conn_srv.close()

    conn = _connect(include_db=True)
    try:
        with conn.cursor(DictCursor) as cur:
            cur.execute(USERS_TABLE_DDL)

            # 1. Seed or update Admin account from ADMIN_PASSWORD in .env
            admin_pw = (ADMIN_SEED.get("password") or "").strip()
            if admin_pw:
                admin_hash = hash_password(admin_pw)
                cur.execute(
                    "SELECT id FROM users WHERE user_code = %s OR email = %s LIMIT 1",
                    (ADMIN_SEED["id"], ADMIN_SEED["email"]),
                )
                existing_admin = cur.fetchone()
                if existing_admin is not None:
                    cur.execute(
                        "UPDATE users SET full_name = %s, password_hash = %s, role = 'admin' WHERE id = %s",
                        (ADMIN_SEED["name"], admin_hash, int(existing_admin["id"])),
                    )
                else:
                    cur.execute(
                        """
                        INSERT INTO users (user_code, full_name, email, phone, password_hash, role, department)
                        VALUES (%s, %s, %s, NULL, %s, 'admin', NULL)
                        """,
                        (ADMIN_SEED["id"], ADMIN_SEED["name"], ADMIN_SEED["email"], admin_hash),
                    )
            else:
                logger.warning("ADMIN_PASSWORD not set in .env; skipping Admin account seed/update.")

            # 2. Seed all Department Officers (D1-D10) if missing and password provided in .env
            for off in OFFICER_SEEDS:
                off_pw = (off.get("password") or "").strip()
                if not off_pw:
                    continue
                cur.execute(
                    "SELECT id FROM users WHERE user_code = %s OR email = %s LIMIT 1",
                    (off["id"], off["email"]),
                )
                if cur.fetchone() is None:
                    cur.execute(
                        """
                        INSERT INTO users (user_code, full_name, email, phone, password_hash, role, department)
                        VALUES (%s, %s, %s, NULL, %s, 'officer', %s)
                        """,
                        (
                            off["id"],
                            off["name"],
                            off["email"],
                            hash_password(off_pw),
                            off["department_id"],
                        ),
                    )

            # 3. Seed sample Citizen account if missing and CITIZEN_SEED_PASSWORD provided in .env
            for cit in CITIZEN_SEEDS:
                cit_pw = (cit.get("password") or "").strip()
                if not cit_pw:
                    continue
                cur.execute(
                    "SELECT id FROM users WHERE user_code = %s OR email = %s LIMIT 1",
                    (cit["id"], cit["email"]),
                )
                if cur.fetchone() is None:
                    cur.execute(
                        """
                        INSERT INTO users (user_code, full_name, email, phone, password_hash, role, department)
                        VALUES (%s, %s, %s, %s, %s, 'citizen', NULL)
                        """,
                        (
                            cit["id"],
                            cit["name"],
                            cit["email"],
                            cit.get("phone"),
                            hash_password(cit_pw),
                        ),
                    )

            cur.execute("SELECT COUNT(*) AS cnt FROM users")
            count_row = cur.fetchone()
            total_users = int(count_row["cnt"]) if count_row is not None else 0

        conn.commit()
        logger.info("MySQL schema & users seeded (%s total users in '%s').", total_users, db_name)
        return {"connected": True, "database": db_name, "users_count": total_users}
    finally:
        conn.close()


def get_user_by_id_or_code(identifier: str) -> Optional[User]:
    conn = _connect(include_db=True)
    try:
        with conn.cursor(DictCursor) as cur:
            if identifier.isdigit():
                cur.execute(
                    "SELECT * FROM users WHERE id = %s OR user_code = %s LIMIT 1",
                    (int(identifier), identifier),
                )
            else:
                cur.execute(
                    "SELECT * FROM users WHERE user_code = %s LIMIT 1",
                    (identifier,),
                )
            row = cur.fetchone()
            return _row_to_user(row) if row is not None else None
    finally:
        conn.close()


def find_user_for_login(identifier: str, role: str) -> Optional[User]:
    norm = identifier.strip().lower()
    role_db = role.strip().lower()
    digits = "".join(ch for ch in norm if ch.isdigit())

    conn = _connect(include_db=True)
    try:
        with conn.cursor(DictCursor) as cur:
            if role_db == "citizen":
                if digits:
                    cur.execute(
                        """
                        SELECT * FROM users
                        WHERE role = 'citizen' AND (LOWER(email) = %s OR phone = %s)
                        LIMIT 1
                        """,
                        (norm, digits),
                    )
                else:
                    cur.execute(
                        """
                        SELECT * FROM users
                        WHERE role = 'citizen' AND LOWER(email) = %s
                        LIMIT 1
                        """,
                        (norm,),
                    )
            elif role_db == "officer":
                if norm.isdigit():
                    cur.execute(
                        """
                        SELECT * FROM users
                        WHERE role = 'officer' AND (LOWER(user_code) = %s OR LOWER(email) = %s OR id = %s)
                        LIMIT 1
                        """,
                        (norm, norm, int(norm)),
                    )
                else:
                    cur.execute(
                        """
                        SELECT * FROM users
                        WHERE role = 'officer' AND (LOWER(user_code) = %s OR LOWER(email) = %s)
                        LIMIT 1
                        """,
                        (norm, norm),
                    )
            elif role_db == "admin":
                admin_username = ADMIN_SEED["username"].strip().lower()
                if norm == admin_username:
                    cur.execute(
                        """
                        SELECT * FROM users
                        WHERE role = 'admin' AND (LOWER(user_code) = %s OR LOWER(email) = %s)
                        LIMIT 1
                        """,
                        (ADMIN_SEED["id"].lower(), ADMIN_SEED["email"].lower()),
                    )
                else:
                    cur.execute(
                        """
                        SELECT * FROM users
                        WHERE role = 'admin' AND (LOWER(email) = %s OR LOWER(user_code) = %s)
                        LIMIT 1
                        """,
                        (norm, norm),
                    )
            else:
                return None

            row = cur.fetchone()
            return _row_to_user(row) if row is not None else None
    finally:
        conn.close()


def create_citizen_user(
    full_name: str, email: str, phone: Optional[str], password_hash: str
) -> User:
    conn = _connect(include_db=True)
    try:
        with conn.cursor(DictCursor) as cur:
            cur.execute("SELECT id FROM users WHERE LOWER(email) = %s LIMIT 1", (email.lower(),))
            if cur.fetchone() is not None:
                raise HTTPException(status_code=400, detail="An account with this email already exists")

            if phone:
                cur.execute("SELECT id FROM users WHERE phone = %s LIMIT 1", (phone,))
                if cur.fetchone() is not None:
                    raise HTTPException(status_code=400, detail="An account with this phone number already exists")

            cur.execute(
                """
                INSERT INTO users (user_code, full_name, email, phone, password_hash, role, department)
                VALUES (NULL, %s, %s, %s, %s, 'citizen', NULL)
                """,
                (full_name, email.lower(), phone, password_hash),
            )
            new_id = cur.lastrowid
            cur.execute("SELECT * FROM users WHERE id = %s LIMIT 1", (new_id,))
            row = cur.fetchone()
        conn.commit()
        if row is None:
            raise HTTPException(status_code=500, detail="Failed to retrieve created user account")
        return _row_to_user(row)
    except HTTPException:
        conn.rollback()
        raise
    except pymysql.IntegrityError as exc:
        conn.rollback()
        raise HTTPException(status_code=400, detail="Email or phone already registered") from exc
    finally:
        conn.close()


def list_all_users() -> List[User]:
    conn = _connect(include_db=True)
    try:
        with conn.cursor(DictCursor) as cur:
            cur.execute("SELECT * FROM users ORDER BY id ASC")
            rows = cur.fetchall()
            return [_row_to_user(r) for r in rows]
    finally:
        conn.close()


def list_officers(department_id: Optional[str] = None) -> List[User]:
    conn = _connect(include_db=True)
    try:
        with conn.cursor(DictCursor) as cur:
            if department_id:
                cur.execute(
                    "SELECT * FROM users WHERE role = 'officer' AND department = %s ORDER BY id ASC",
                    (department_id,),
                )
            else:
                cur.execute("SELECT * FROM users WHERE role = 'officer' ORDER BY id ASC")
            rows = cur.fetchall()
            return [_row_to_user(r) for r in rows]
    finally:
        conn.close()


def check_mysql_health() -> Dict[str, Any]:
    cfg = _get_mysql_config()
    try:
        conn = _connect(include_db=True)
        try:
            with conn.cursor(DictCursor) as cur:
                cur.execute("SELECT COUNT(*) AS cnt FROM users")
                count_row = cur.fetchone()
                cnt = int(count_row["cnt"]) if count_row is not None else 0
            return {"status": "connected", "database": cfg["database"], "users_count": cnt}
        finally:
            conn.close()
    except Exception as exc:
        logger.error("MySQL health check failed: %s", exc)
        return {"status": "unavailable", "database": cfg["database"]}
