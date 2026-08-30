"""
MetrIQ Role-Based Access Control (RBAC) Module
Defines System Roles (ADMIN, INSPECTOR, SUPERVISOR, AUDITOR) and Permission Matrix.
"""

from __future__ import annotations

from typing import Dict, List

ROLES = {
    "INSPECTOR": {
        "label": "Legal Metrology Inspector",
        "description": "Scans products, extracts declarations, verifies evidence, and generates statutory inspection reports.",
        "permissions": ["create_inspection", "edit_extracted_text", "view_history", "download_report", "scan_ecommerce"]
    },
    "SUPERVISOR": {
        "label": "Department Supervisor",
        "description": "Reviews inspector findings, approves/rejects non-compliance flags, views regional analytics, and monitors enforcement.",
        "permissions": ["create_inspection", "edit_extracted_text", "override_findings", "approve_inspection", "view_history", "download_report", "view_analytics", "scan_ecommerce"]
    },
    "AUDITOR": {
        "label": "Legal & Quality Auditor",
        "description": "Read-only access to historical inspections, evidence trails, and statutory audit logs.",
        "permissions": ["view_history", "download_report", "view_analytics", "view_audit_logs"]
    },
    "ADMIN": {
        "label": "System Administrator",
        "description": "Full administrative control over user accounts, RBAC roles, rules version updates, and system configuration.",
        "permissions": ["create_inspection", "edit_extracted_text", "override_findings", "approve_inspection", "manage_users", "manage_rules", "view_history", "download_report", "view_analytics", "view_audit_logs"]
    }
}


def has_permission(user_role: str, permission: str) -> bool:
    """Check if given role possesses specified permission."""
    role_config = ROLES.get(user_role.upper(), {})
    return permission in role_config.get("permissions", [])
