"""
MetrIQ Audit Logging Module
Tracks user actions, field edits, inspector overrides, and statutory report downloads for government accountability.
"""

from __future__ import annotations

from database import log_action


def record_event(user_name: str, user_role: str, action: str, inspection_id: str = "", details: str = "") -> None:
    """Record an audit trail event in the persistent database."""
    log_action(user_name, user_role, action, inspection_id, details)
