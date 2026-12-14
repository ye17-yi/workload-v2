"""Statistics dashboard and CSV export."""
import csv
import io

from flask import Blueprint, Response, current_app, render_template, request

from .. import repository as repo

bp = Blueprint("stats", __name__)


@bp.get("/")
def index():
    semester = request.args.get("semester", "").strip()
    condition = semester or None
    data = {
        "by_teacher": repo.stats_by_teacher(condition),
        "by_course": repo.stats_by_course(condition),
        "by_semester": repo.stats_by_semester(),
    }
    return render_template(
        "index.html",
        stats=data,
        semester=semester,
        summary=repo.summary(condition),
        semesters=current_app.config["SEMESTERS"],
        status_labels=current_app.config["STATUS_LABELS"],
    )


@bp.get("/stats")
def stats():
    semester = request.args.get("semester", "").strip()
    condition = semester or None
    data = {
        "by_teacher": repo.stats_by_teacher(condition),
        "by_course": repo.stats_by_course(condition),
        "by_semester": repo.stats_by_semester(),
    }
    return render_template(
        "stats.html",
        stats=data,
        semester=semester,
        summary=repo.summary(condition),
        semesters=current_app.config["SEMESTERS"],
    )


@bp.get("/stats/export.csv")
def export_csv():
    semester = request.args.get("semester", "").strip() or None
    rows = repo.stats_by_teacher(semester)
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["教师工号", "教师姓名", "职称", "院系", "记录数", "总授课学时", "折算工作量"])
    for row in rows:
        writer.writerow([row["code"], row["name"], row["title"], row["department"],
                         row["record_count"], row["hours"], row["workload"]])
    filename = f"workload_stats_{semester or 'all'}.csv"
    return Response(
        "\ufeff" + output.getvalue(),
        mimetype="text/csv; charset=utf-8",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
