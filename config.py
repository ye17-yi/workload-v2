"""Application configuration."""

import os


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-only-change-me")
    SEMESTERS = [
        "2025-2026-1",
        "2025-2026-2",
        "2026-2027-1",
        "2026-2027-2",
    ]
    TITLES = ["教授", "副教授", "讲师", "助教", "其他"]
    STATUS_LABELS = {
        "draft": "草稿",
        "pending": "待审核",
        "approved": "已通过",
        "rejected": "已退回",
    }
