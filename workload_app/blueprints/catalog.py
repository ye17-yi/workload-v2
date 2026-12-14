"""Teacher and course catalog management."""
from flask import Blueprint, flash, redirect, render_template, request, url_for

from .. import repository as repo

bp = Blueprint("catalog", __name__)


@bp.get("/teachers")
def teachers():
    keyword = request.args.get("q", "").strip()
    return render_template("teachers.html", teachers=repo.list_teachers(keyword), keyword=keyword)


@bp.route("/teachers/new", methods=("GET", "POST"))
def teacher_new():
    if request.method == "POST":
        data = {
            "code": request.form.get("code", "").strip(),
            "name": request.form.get("name", "").strip(),
            "title": request.form.get("title", "").strip(),
            "department": request.form.get("department", "").strip(),
        }
        errors = []
        if not data["code"]:
            errors.append("请填写工号")
        if not data["name"]:
            errors.append("请填写姓名")
        if not data["department"]:
            errors.append("请填写所属院系")
        if data["code"] and repo.teacher_code_exists(data["code"]):
            errors.append(f'工号 {data["code"]} 已存在')
        if errors:
            for error in errors:
                flash(error, "error")
            return render_template("teacher_form.html", teacher=data, is_new=True), 400
        repo.create_teacher(**data)
        flash("教师信息已保存", "ok")
        return redirect(url_for("catalog.teachers"))
    return render_template("teacher_form.html", teacher={}, is_new=True)


@bp.route("/teachers/<int:teacher_id>/edit", methods=("GET", "POST"))
def teacher_edit(teacher_id: int):
    teacher = repo.get_teacher(teacher_id)
    if teacher is None:
        return render_template("error.html", code=404, message="教师不存在"), 404
    if request.method == "POST":
        data = {
            "code": request.form.get("code", "").strip(),
            "name": request.form.get("name", "").strip(),
            "title": request.form.get("title", "").strip(),
            "department": request.form.get("department", "").strip(),
        }
        errors = []
        if not data["code"]:
            errors.append("请填写工号")
        if not data["name"]:
            errors.append("请填写姓名")
        if not data["department"]:
            errors.append("请填写所属院系")
        if data["code"] and repo.teacher_code_exists(data["code"], teacher_id):
            errors.append(f'工号 {data["code"]} 已存在')
        if errors:
            for error in errors:
                flash(error, "error")
            data["id"] = teacher_id
            return render_template("teacher_form.html", teacher=data, is_new=False), 400
        repo.update_teacher(teacher_id, **data)
        flash("教师信息已更新", "ok")
        return redirect(url_for("catalog.teachers"))
    return render_template("teacher_form.html", teacher=teacher, is_new=False)


@bp.post("/teachers/<int:teacher_id>/delete")
def teacher_delete(teacher_id: int):
    try:
        repo.delete_teacher(teacher_id)
        flash("教师已删除", "ok")
    except ValueError as exc:
        flash(str(exc), "error")
    return redirect(url_for("catalog.teachers"))


@bp.get("/courses")
def courses():
    keyword = request.args.get("q", "").strip()
    return render_template("courses.html", courses=repo.list_courses(keyword), keyword=keyword)


@bp.route("/courses/new", methods=("GET", "POST"))
def course_new():
    if request.method == "POST":
        data = {
            "code": request.form.get("code", "").strip(),
            "name": request.form.get("name", "").strip(),
            "credit": request.form.get("credit", "").strip(),
            "hours": request.form.get("hours", "").strip(),
        }
        errors = []
        if not data["code"]:
            errors.append("请填写课程代码")
        if not data["name"]:
            errors.append("请填写课程名称")
        if data["code"] and repo.course_code_exists(data["code"]):
            errors.append(f'课程代码 {data["code"]} 已存在')
        try:
            credit = float(data["credit"] or 0)
            if credit < 0:
                raise ValueError
        except ValueError:
            errors.append("学分必须是不小于 0 的数字")
            credit = 0
        try:
            hours = int(data["hours"] or 0)
            if hours < 0:
                raise ValueError
        except ValueError:
            errors.append("计划学时必须是不小于 0 的整数")
            hours = 0
        if errors:
            for error in errors:
                flash(error, "error")
            return render_template("course_form.html", course=data, is_new=True), 400
        repo.create_course(data["code"], data["name"], credit, hours)
        flash("课程信息已保存", "ok")
        return redirect(url_for("catalog.courses"))
    return render_template("course_form.html", course={}, is_new=True)


@bp.route("/courses/<int:course_id>/edit", methods=("GET", "POST"))
def course_edit(course_id: int):
    course = repo.get_course(course_id)
    if course is None:
        return render_template("error.html", code=404, message="课程不存在"), 404
    if request.method == "POST":
        data = {
            "code": request.form.get("code", "").strip(),
            "name": request.form.get("name", "").strip(),
            "credit": request.form.get("credit", "").strip(),
            "hours": request.form.get("hours", "").strip(),
        }
        errors = []
        if not data["code"]:
            errors.append("请填写课程代码")
        if not data["name"]:
            errors.append("请填写课程名称")
        if data["code"] and repo.course_code_exists(data["code"], course_id):
            errors.append(f'课程代码 {data["code"]} 已存在')
        try:
            credit = float(data["credit"] or 0)
            if credit < 0:
                raise ValueError
        except ValueError:
            errors.append("学分必须是不小于 0 的数字")
            credit = 0
        try:
            hours = int(data["hours"] or 0)
            if hours < 0:
                raise ValueError
        except ValueError:
            errors.append("计划学时必须是不小于 0 的整数")
            hours = 0
        if errors:
            for error in errors:
                flash(error, "error")
            data["id"] = course_id
            return render_template("course_form.html", course=data, is_new=False), 400
        repo.update_course(course_id, data["code"], data["name"], credit, hours)
        flash("课程信息已更新", "ok")
        return redirect(url_for("catalog.courses"))
    return render_template("course_form.html", course=course, is_new=False)


@bp.post("/courses/<int:course_id>/delete")
def course_delete(course_id: int):
    try:
        repo.delete_course(course_id)
        flash("课程已删除", "ok")
    except ValueError as exc:
        flash(str(exc), "error")
    return redirect(url_for("catalog.courses"))
