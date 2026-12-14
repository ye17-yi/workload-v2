"""Workload entry, editing, and query."""
from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask import current_app

from .. import repository as repo

bp = Blueprint("workloads", __name__)


def _form_data(form):
    return {
        "teacher_id": form.get("teacher_id", type=int) or 0,
        "course_id": form.get("course_id", type=int) or 0,
        "semester": form.get("semester", "").strip(),
        "class_name": form.get("class_name", "").strip(),
        "teach_hours": form.get("teach_hours", "").strip(),
        "coefficient": form.get("coefficient", "").strip(),
        "note": form.get("note", "").strip(),
    }


def _validate(data):
    errors = []
    if not data["teacher_id"] or not repo.get_teacher(data["teacher_id"]):
        errors.append("请选择有效的教师")
    if not data["course_id"] or not repo.get_course(data["course_id"]):
        errors.append("请选择有效的课程")
    if not data["semester"]:
        errors.append("请选择学期")
    try:
        hours = float(data["teach_hours"])
        if hours <= 0 or hours > 1000:
            raise ValueError
    except (TypeError, ValueError):
        errors.append("授课学时必须为 0~1000 之间的正数")
    try:
        coefficient = float(data["coefficient"])
        if coefficient <= 0 or coefficient > 10:
            raise ValueError
    except (TypeError, ValueError):
        errors.append("工作量系数必须为 0~10 之间的正数")
    return errors


@bp.get("/workloads")
def list_workloads():
    filters = {
        "teacher_id": request.args.get("teacher_id", type=int) or 0,
        "course_id": request.args.get("course_id", type=int) or 0,
        "semester": request.args.get("semester", "").strip(),
    }
    rows = repo.list_workloads(
        teacher_id=filters["teacher_id"] or None,
        course_id=filters["course_id"] or None,
        semester=filters["semester"] or None,
    )
    return render_template(
        "workloads.html",
        workloads=rows,
        filters=filters,
        teachers=repo.list_teachers(),
        courses=repo.list_courses(),
        semesters=current_app.config["SEMESTERS"],
        status_labels=current_app.config["STATUS_LABELS"],
    )


@bp.route("/workloads/new", methods=("GET", "POST"))
def workload_new():
    teachers = repo.list_teachers()
    courses = repo.list_courses()
    if not teachers or not courses:
        flash("请先维护教师和课程基础数据", "error")
        return redirect(url_for("workloads.list_workloads"))
    if request.method == "POST":
        data = _form_data(request.form)
        errors = _validate(data)
        if errors:
            for error in errors:
                flash(error, "error")
            return render_template("workload_form.html", workload=data, teachers=teachers,
                                   courses=courses, semesters=current_app.config["SEMESTERS"],
                                   is_new=True), 400
        repo.create_workload(
            data["teacher_id"], data["course_id"], data["semester"], data["class_name"],
            float(data["teach_hours"]), float(data["coefficient"]), data["note"],
        )
        flash("工作量记录已保存为草稿", "ok")
        return redirect(url_for("workloads.list_workloads"))
    data = {
        "teacher_id": teachers[0]["id"],
        "course_id": courses[0]["id"],
        "semester": current_app.config["SEMESTERS"][2],
        "class_name": "",
        "teach_hours": "",
        "coefficient": "1.0",
        "note": "",
    }
    return render_template("workload_form.html", workload=data, teachers=teachers,
                           courses=courses, semesters=current_app.config["SEMESTERS"], is_new=True)


@bp.route("/workloads/<int:workload_id>/edit", methods=("GET", "POST"))
def workload_edit(workload_id: int):
    workload = repo.get_workload(workload_id)
    if workload is None:
        return render_template("error.html", code=404, message="工作量记录不存在"), 404
    if workload["status"] not in ("draft", "rejected"):
        flash("只有草稿或已退回的记录可以编辑", "error")
        return redirect(url_for("workloads.list_workloads"))
    teachers = repo.list_teachers()
    courses = repo.list_courses()
    if request.method == "POST":
        data = _form_data(request.form)
        errors = _validate(data)
        if errors:
            for error in errors:
                flash(error, "error")
            data["id"] = workload_id
            return render_template("workload_form.html", workload=data, teachers=teachers,
                                   courses=courses, semesters=current_app.config["SEMESTERS"],
                                   is_new=False), 400
        repo.update_workload(
            workload_id, data["teacher_id"], data["course_id"], data["semester"],
            data["class_name"], float(data["teach_hours"]), float(data["coefficient"]),
            data["note"],
        )
        flash("工作量记录已更新并回到草稿状态", "ok")
        return redirect(url_for("workloads.list_workloads"))
    return render_template("workload_form.html", workload=workload, teachers=teachers,
                           courses=courses, semesters=current_app.config["SEMESTERS"], is_new=False)


@bp.post("/workloads/<int:workload_id>/delete")
def workload_delete(workload_id: int):
    workload = repo.get_workload(workload_id)
    if workload is None:
        flash("工作量记录不存在", "error")
    elif workload["status"] in ("pending", "approved"):
        flash("待审核或已通过的记录不能删除", "error")
    else:
        repo.delete_workload(workload_id)
        flash("工作量记录已删除", "ok")
    return redirect(url_for("workloads.list_workloads"))


@bp.post("/workloads/<int:workload_id>/submit")
def workload_submit(workload_id: int):
    workload = repo.get_workload(workload_id)
    if workload is None:
        flash("工作量记录不存在", "error")
    elif workload["status"] not in ("draft", "rejected"):
        flash("只有草稿或已退回的记录可以提交", "error")
    else:
        repo.set_status(workload_id, "pending")
        repo.add_log(workload_id, "submit", "", "教师")
        flash("已提交，等待审核", "ok")
    return redirect(url_for("workloads.list_workloads"))
