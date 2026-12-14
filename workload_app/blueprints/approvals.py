"""Approval workflow for submitted workload records."""
from flask import Blueprint, flash, redirect, render_template, request, url_for

from .. import repository as repo

bp = Blueprint("approvals", __name__)


@bp.get("/approvals")
def index():
    pending = repo.list_pending()
    logs = {row["id"]: repo.list_logs(row["id"]) for row in pending}
    return render_template("approvals.html", pending=pending, logs=logs)


@bp.post("/approvals/<int:workload_id>/approve")
def approve(workload_id: int):
    workload = repo.get_workload(workload_id)
    if workload is None or workload["status"] != "pending":
        flash("该记录不在待审核状态", "error")
    else:
        comment = request.form.get("comment", "").strip() or "同意"
        repo.set_status(workload_id, "approved")
        repo.add_log(workload_id, "approve", comment, "审核人")
        flash("已审核通过", "ok")
    return redirect(url_for("approvals.index"))


@bp.post("/approvals/<int:workload_id>/reject")
def reject(workload_id: int):
    workload = repo.get_workload(workload_id)
    if workload is None or workload["status"] != "pending":
        flash("该记录不在待审核状态", "error")
    else:
        comment = request.form.get("comment", "").strip() or "请补充材料"
        repo.set_status(workload_id, "rejected")
        repo.add_log(workload_id, "reject", comment, "审核人")
        flash("已退回修改", "ok")
    return redirect(url_for("approvals.index"))
