"""
MetrIQ SQLite Persistent Database Layer
Manages Inspections, Product Enforcement History, Audit Logs, and User RBAC.
"""

from __future__ import annotations

import json
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

DB_PATH = Path(__file__).parent / "metriq.db"


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    """Initialize database tables if they do not exist."""
    with get_connection() as conn:
        cursor = conn.cursor()

        # Inspections Table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS inspections (
                inspection_id TEXT PRIMARY KEY,
                timestamp TEXT NOT NULL,
                inspector TEXT NOT NULL,
                location TEXT NOT NULL,
                product_id TEXT NOT NULL,
                product_name TEXT NOT NULL,
                category TEXT NOT NULL,
                status TEXT NOT NULL,
                score INTEGER NOT NULL,
                violations_count INTEGER NOT NULL,
                panels_data TEXT,
                ocr_blocks TEXT,
                structured_model TEXT,
                checks_json TEXT,
                violations_json TEXT,
                rules_version TEXT NOT NULL
            )
        """)

        # Products Table (Enforcement Intelligence)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS products (
                product_id TEXT PRIMARY KEY,
                product_name TEXT NOT NULL,
                category TEXT NOT NULL,
                manufacturer TEXT,
                first_inspected TEXT NOT NULL,
                last_inspected TEXT NOT NULL,
                total_inspections INTEGER DEFAULT 1,
                compliant_count INTEGER DEFAULT 0,
                non_compliant_count INTEGER DEFAULT 0,
                review_count INTEGER DEFAULT 0,
                recurring_issues TEXT
            )
        """)

        # Audit Logs Table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS audit_logs (
                log_id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                user_name TEXT NOT NULL,
                user_role TEXT NOT NULL,
                action TEXT NOT NULL,
                inspection_id TEXT,
                details TEXT
            )
        """)

        # Users Table (RBAC)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                username TEXT PRIMARY KEY,
                full_name TEXT NOT NULL,
                role TEXT NOT NULL,
                email TEXT,
                department TEXT
            )
        """)

        # Seed Default Users if empty
        cursor.execute("SELECT COUNT(*) FROM users")
        if cursor.fetchone()[0] == 0:
            default_users = [
                ("inspector_rajesh", "Inspector Rajesh Kumar", "INSPECTOR", "rajesh.k@doca.gov.in", "Delhi Circle"),
                ("supervisor_sharma", "Supervisor Sunita Sharma", "SUPERVISOR", "sunita.s@doca.gov.in", "Northern Region"),
                ("admin_do_ca", "Admin Central Officer", "ADMIN", "admin@doca.gov.in", "Headquarters New Delhi"),
                ("auditor_verma", "Auditor Amit Verma", "AUDITOR", "amit.v@doca.gov.in", "Legal Audit Cell")
            ]
            cursor.executemany(
                "INSERT INTO users (username, full_name, role, email, department) VALUES (?, ?, ?, ?, ?)",
                default_users
            )

        conn.commit()


def save_inspection(inspection_data: Dict[str, Any]) -> None:
    """Save inspection record and update product history."""
    init_db()
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT OR REPLACE INTO inspections (
                inspection_id, timestamp, inspector, location, product_id,
                product_name, category, status, score, violations_count,
                panels_data, ocr_blocks, structured_model, checks_json,
                violations_json, rules_version
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            inspection_data["inspection_id"],
            inspection_data.get("timestamp", datetime.now().isoformat()),
            inspection_data.get("inspector", "Unknown Inspector"),
            inspection_data.get("location", "Unknown Location"),
            inspection_data.get("product_id", "PROD-GENERIC"),
            inspection_data.get("product_name", "Packaged Commodity"),
            inspection_data.get("category", "General Packaged Commodity"),
            inspection_data["status"],
            inspection_data.get("score", 0),
            inspection_data.get("violations_count", len(inspection_data.get("violations", []))),
            json.dumps(inspection_data.get("panels_data", [])),
            json.dumps(inspection_data.get("ocr_blocks", [])),
            json.dumps(inspection_data.get("structured_model", {})),
            json.dumps(inspection_data.get("checks", [])),
            json.dumps(inspection_data.get("violations", [])),
            inspection_data.get("rules_version", "v1.0")
        ))

        # Update Product Enforcement Intelligence
        prod_id = inspection_data.get("product_id", "PROD-GENERIC")
        prod_name = inspection_data.get("product_name", "Packaged Commodity")
        category = inspection_data.get("category", "General Packaged Commodity")
        manufacturer = inspection_data.get("structured_model", {}).get("manufacturer", "")
        status = inspection_data["status"]
        now_str = datetime.now().isoformat()

        cursor.execute("SELECT * FROM products WHERE product_id = ?", (prod_id,))
        existing = cursor.fetchone()

        if existing:
            total = existing["total_inspections"] + 1
            comp = existing["compliant_count"] + (1 if status == "COMPLIANT" else 0)
            non_comp = existing["non_compliant_count"] + (1 if status == "NON-COMPLIANT" else 0)
            rev = existing["review_count"] + (1 if status == "REVIEW" else 0)

            cursor.execute("""
                UPDATE products SET
                    last_inspected = ?,
                    total_inspections = ?,
                    compliant_count = ?,
                    non_compliant_count = ?,
                    review_count = ?
                WHERE product_id = ?
            """, (now_str, total, comp, non_comp, rev, prod_id))
        else:
            comp = 1 if status == "COMPLIANT" else 0
            non_comp = 1 if status == "NON-COMPLIANT" else 0
            rev = 1 if status == "REVIEW" else 0
            cursor.execute("""
                INSERT INTO products (
                    product_id, product_name, category, manufacturer,
                    first_inspected, last_inspected, total_inspections,
                    compliant_count, non_compliant_count, review_count
                ) VALUES (?, ?, ?, ?, ?, ?, 1, ?, ?, ?)
            """, (prod_id, prod_name, category, manufacturer, now_str, now_str, comp, non_comp, rev))

        conn.commit()


def get_all_inspections() -> List[Dict[str, Any]]:
    """Retrieve all inspection records ordered by timestamp descending."""
    init_db()
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM inspections ORDER BY timestamp DESC")
        rows = cursor.fetchall()
        results = []
        for r in rows:
            d = dict(r)
            d["checks"] = json.loads(d.get("checks_json") or "[]")
            d["violations"] = json.loads(d.get("violations_json") or "[]")
            d["structured_model"] = json.loads(d.get("structured_model") or "{}")
            results.append(d)
        return results


def get_inspection_by_id(inspection_id: str) -> Optional[Dict[str, Any]]:
    """Retrieve single inspection by ID."""
    init_db()
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM inspections WHERE inspection_id = ?", (inspection_id,))
        row = cursor.fetchone()
        if not row:
            return None
        d = dict(row)
        d["checks"] = json.loads(d.get("checks_json") or "[]")
        d["violations"] = json.loads(d.get("violations_json") or "[]")
        d["structured_model"] = json.loads(d.get("structured_model") or "{}")
        d["panels_data"] = json.loads(d.get("panels_data") or "[]")
        d["ocr_blocks"] = json.loads(d.get("ocr_blocks") or "[]")
        return d


def get_all_products() -> List[Dict[str, Any]]:
    """Retrieve all product records for enforcement history."""
    init_db()
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM products ORDER BY last_inspected DESC")
        return [dict(r) for r in cursor.fetchall()]


def get_audit_logs() -> List[Dict[str, Any]]:
    """Retrieve audit trail logs."""
    init_db()
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM audit_logs ORDER BY timestamp DESC LIMIT 100")
        return [dict(r) for r in cursor.fetchall()]


def log_action(user_name: str, user_role: str, action: str, inspection_id: str = "", details: str = "") -> None:
    """Record an audit trail event."""
    init_db()
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO audit_logs (timestamp, user_name, user_role, action, inspection_id, details)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (datetime.now().isoformat(), user_name, user_role, action, inspection_id, details))
        conn.commit()


# Initialize database on import
init_db()
