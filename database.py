"""MySQL Connector/Python database layer for LifeLink.

All queries use parameterized placeholders (%s) to prevent SQL injection.
Database errors (triggers, CHECK/UNIQUE/FK constraints, procedures, roles)
are translated into clear, user-friendly messages.
"""

from __future__ import annotations

from typing import Any, Optional, Sequence

try:
    import mysql.connector
    from mysql.connector import Error as MySQLError
except ImportError:  # Allows UI import check even before package install
    mysql = None  # type: ignore[assignment]
    MySQLError = Exception  # type: ignore[assignment,misc]


class DatabaseError(Exception):
    """Application-level wrapper around MySQL errors."""

    def __init__(self, message: str, errno: Optional[int] = None, raw: str = ""):
        super().__init__(message)
        self.errno = errno
        self.raw = raw


def translate_mysql_error(err: Exception) -> DatabaseError:
    """Convert a mysql.connector.Error into a readable DatabaseError."""
    errno = getattr(err, "errno", None)
    msg = getattr(err, "msg", str(err)) or str(err)

    if errno == 1644:
        # Custom trigger / stored procedure SIGNAL SQLSTATE '45000'
        return DatabaseError(msg, errno=errno, raw=str(err))
    if errno == 1062:
        low = msg.lower()
        if "phone" in low:
            return DatabaseError("Duplicate phone number: this contact number is already registered.", errno, str(err))
        if "donation_id" in low:
            return DatabaseError("A blood unit already exists for this donation.", errno, str(err))
        if "unit_id" in low:
            return DatabaseError("This blood unit has already been issued.", errno, str(err))
        return DatabaseError(f"Duplicate entry: {msg}", errno, str(err))
    if errno == 1451:
        return DatabaseError(
            "Cannot delete this record because it is referenced by other records in the database.",
            errno,
            str(err),
        )
    if errno == 1452:
        return DatabaseError(
            "Invalid reference: one of the selected related records (blood group, donor, bank, camp, or hospital) does not exist.",
            errno,
            str(err),
        )
    if errno == 3819:
        low = msg.lower()
        if "phone" in low:
            return DatabaseError("Phone number must contain exactly 10 digits.", errno, str(err))
        if "volume_ml" in low:
            return DatabaseError("Donation volume must be between 300 and 500 ml.", errno, str(err))
        if "hemoglobin" in low:
            return DatabaseError("Hemoglobin level must be at least 12.5 g/dL.", errno, str(err))
        if "gender" in low:
            return DatabaseError("Gender must be M, F, or O.", errno, str(err))
        if "units_required" in low:
            return DatabaseError("Units required must be between 1 and 10.", errno, str(err))
        if "urgency" in low:
            return DatabaseError("Urgency must be Normal, Urgent, or Critical.", errno, str(err))
        if "status" in low:
            return DatabaseError("Invalid status value for this record.", errno, str(err))
        return DatabaseError(f"Validation check failed: {msg}", errno, str(err))
    if errno == 1045:
        return DatabaseError("Access denied: invalid MySQL username or password.", errno, str(err))
    if errno == 1049:
        return DatabaseError(
            "Database 'lifelink_db' was not found. Please run sql/lifelink_database.sql in MySQL Workbench first.",
            errno,
            str(err),
        )
    if errno == 1142:
        return DatabaseError(
            f"Permission denied for your database role: {msg}",
            errno,
            str(err),
        )
    if errno in (2002, 2003, 2006, 2013):
        return DatabaseError(
            "Cannot connect to MySQL Server. Verify MySQL is running and check host/port in Database Settings.",
            errno,
            str(err),
        )
    if "auth_gssapi_client" in msg.lower():
        return DatabaseError(
            "Port 3306 is running MariaDB with Windows GSSAPI auth, which mysql-connector-python cannot use.\n"
            "Fix: Sign in with a password-auth user (e.g. ll_admin after running sql/lifelink_database.sql), "
            "switch root to mysql_native_password in MariaDB, or connect to MySQL 8.0.",
            errno,
            str(err),
        )
    return DatabaseError(msg, errno=errno, raw=str(err))


class DatabaseManager:
    """Manages a MySQL connection and provides safe query/procedure helpers."""

    def __init__(self, config: dict):
        self.config = dict(config)
        self.conn = None

    @property
    def connected(self) -> bool:
        return self.conn is not None and self.conn.is_connected()

    @property
    def current_user(self) -> str:
        return str(self.config.get("user", ""))

    @property
    def current_db(self) -> str:
        return str(self.config.get("database", "lifelink_db"))

    def connect(self) -> None:
        if mysql is None:
            raise DatabaseError(
                "mysql-connector-python is not installed. Run: pip install -r requirements.txt"
            )
        try:
            self.conn = mysql.connector.connect(
                host=self.config.get("host", "localhost"),
                port=int(self.config.get("port", 3306)),
                database=self.config.get("database", "lifelink_db"),
                user=self.config.get("user", "root"),
                password=self.config.get("password", ""),
                autocommit=True,
                connection_timeout=8,
            )
        except Exception as err:
            self.conn = None
            raise translate_mysql_error(err) from err

    def close(self) -> None:
        if self.conn is not None:
            try:
                self.conn.close()
            except Exception:
                pass
            self.conn = None

    def _ensure_connection(self) -> None:
        if not self.connected:
            self.connect()
            return
        try:
            self.conn.ping(reconnect=True, attempts=1, delay=0)
        except Exception as err:
            raise translate_mysql_error(err) from err

    def fetch_all(self, query: str, params: Optional[Sequence[Any]] = None) -> list[dict]:
        self._ensure_connection()
        cursor = None
        try:
            cursor = self.conn.cursor(dictionary=True)
            cursor.execute(query, tuple(params) if params else None)
            rows = cursor.fetchall()
            return list(rows) if rows else []
        except Exception as err:
            raise translate_mysql_error(err) from err
        finally:
            if cursor is not None:
                cursor.close()

    def fetch_one(self, query: str, params: Optional[Sequence[Any]] = None) -> Optional[dict]:
        rows = self.fetch_all(query, params)
        return rows[0] if rows else None

    def fetch_scalar(self, query: str, params: Optional[Sequence[Any]] = None, default: Any = 0) -> Any:
        row = self.fetch_one(query, params)
        if not row:
            return default
        value = next(iter(row.values()))
        return default if value is None else value

    def execute(self, query: str, params: Optional[Sequence[Any]] = None) -> tuple[int, Optional[int]]:
        """Execute INSERT/UPDATE/DELETE and return (rowcount, lastrowid)."""
        self._ensure_connection()
        cursor = None
        try:
            cursor = self.conn.cursor()
            cursor.execute(query, tuple(params) if params else None)
            self.conn.commit()
            return cursor.rowcount, cursor.lastrowid
        except Exception as err:
            try:
                if self.conn and self.conn.is_connected():
                    self.conn.rollback()
            except Exception:
                pass
            raise translate_mysql_error(err) from err
        finally:
            if cursor is not None:
                cursor.close()

    def call_procedure(self, proc_name: str, args: Sequence[Any] = ()) -> list[list[dict]]:
        """Call a MySQL stored procedure, collect all result sets, and restore autocommit.

        Note: sp_issue_blood sets session AUTOCOMMIT = 0 internally in the report's
        SQL script, so we explicitly restore autocommit = True afterward so all
        subsequent reads and writes behave predictably.
        """
        self._ensure_connection()
        cursor = None
        results: list[list[dict]] = []
        try:
            cursor = self.conn.cursor(dictionary=True)
            cursor.callproc(proc_name, tuple(args))
            for result in cursor.stored_results():
                results.append(list(result.fetchall()))
            try:
                self.conn.commit()
            except Exception:
                pass
            return results
        except Exception as err:
            try:
                if self.conn and self.conn.is_connected():
                    self.conn.rollback()
            except Exception:
                pass
            raise translate_mysql_error(err) from err
        finally:
            if cursor is not None:
                try:
                    cursor.close()
                except Exception:
                    pass
            try:
                if self.conn and self.conn.is_connected():
                    cur_fix = self.conn.cursor()
                    cur_fix.execute("SET AUTOCOMMIT = 1")
                    cur_fix.close()
                    self.conn.autocommit = True
            except Exception:
                pass

    def get_role_label(self) -> str:
        """Infer a friendly display role from the MySQL account name."""
        user = self.current_user.lower()
        if "labtech" in user:
            return "Lab Technician"
        if "hospital" in user:
            return "Hospital User"
        return "Administrator"
