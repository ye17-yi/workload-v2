"""Data access layer for the workload v2 application."""

from .db import get_db


def _query(sql: str, params=(), one: bool = False):
    rows = get_db().execute(sql, params).fetchall()
    if one:
        return rows[0] if rows else None
    return rows


def _execute(sql: str, params=()):
    db = get_db()
    cur = db.execute(sql, params)
    db.commit()
    return cur


# ---------------------------------------------------------------- teachers

def list_teachers(keyword: str = ""):
    sql = """
        SELECT t.*, (SELECT COUNT(*) FROM workload w WHERE w.teacher_id = t.id) AS record_count
        FROM teacher t
    """
    params = []
    if keyword:
        sql += " WHERE t.code LIKE ? OR t.name LIKE ? OR t.department LIKE ?"
        like = f"%{keyword}%"
        params = [like, like, like]
    sql += " ORDER BY t.code"
    return _query(sql, params)


def get_teacher(teacher_id: int):
    return _query("SELECT * FROM teacher WHERE id = ?", (teacher_id,), one=True)


def teacher_code_exists(code: str, exclude_id: int | None = None) -> bool:
    sql = "SELECT COUNT(*) AS n FROM teacher WHERE code = ?"
    params = [code]
    if exclude_id is not None:
        sql += " AND id <> ?"
        params.append(exclude_id)
    return _query(sql, params, one=True)["n"] > 0


def create_teacher(code: str, name: str, title: str, department: str):
    return _execute(
        "INSERT INTO teacher (code, name, title, department) VALUES (?, ?, ?, ?)",
        (code, name, title, department),
    ).lastrowid


def update_teacher(teacher_id: int, code: str, name: str, title: str, department: str):
    _execute(
        "UPDATE teacher SET code = ?, name = ?, title = ?, department = ? WHERE id = ?",
        (code, name, title, department, teacher_id),
    )


def delete_teacher(teacher_id: int) -> None:
    used = _query("SELECT COUNT(*) AS n FROM workload WHERE teacher_id = ?", (teacher_id,), one=True)["n"]
    if used:
        raise ValueError(f"该教师已被 {used} 条工作量记录引用，不能删除")
    _execute("DELETE FROM teacher WHERE id = ?", (teacher_id,))


# ---------------------------------------------------------------- courses

def list_courses(keyword: str = ""):
    sql = """
        SELECT c.*, (SELECT COUNT(*) FROM workload w WHERE w.course_id = c.id) AS record_count
        FROM course c
    """
    params = []
    if keyword:
        sql += " WHERE c.code LIKE ? OR c.name LIKE ?"
        like = f"%{keyword}%"
        params = [like, like]
    sql += " ORDER BY c.code"
    return _query(sql, params)


def get_course(course_id: int):
    return _query("SELECT * FROM course WHERE id = ?", (course_id,), one=True)


def course_code_exists(code: str, exclude_id: int | None = None) -> bool:
    sql = "SELECT COUNT(*) AS n FROM course WHERE code = ?"
    params = [code]
    if exclude_id is not None:
        sql += " AND id <> ?"
        params.append(exclude_id)
    return _query(sql, params, one=True)["n"] > 0


def create_course(code: str, name: str, credit: float, hours: int):
    return _execute(
        "INSERT INTO course (code, name, credit, hours) VALUES (?, ?, ?, ?)",
        (code, name, credit, hours),
    ).lastrowid


def update_course(course_id: int, code: str, name: str, credit: float, hours: int):
    _execute(
        "UPDATE course SET code = ?, name = ?, credit = ?, hours = ? WHERE id = ?",
        (code, name, credit, hours, course_id),
    )


def delete_course(course_id: int) -> None:
    used = _query("SELECT COUNT(*) AS n FROM workload WHERE course_id = ?", (course_id,), one=True)["n"]
    if used:
        raise ValueError(f"该课程已被 {used} 条工作量记录引用，不能删除")
    _execute("DELETE FROM course WHERE id = ?", (course_id,))


# ---------------------------------------------------------------- workloads

_WORKLOAD_SELECT = """
    SELECT w.*, w.teach_hours * w.coefficient AS workload,
           t.code AS teacher_code, t.name AS teacher_name, t.title AS teacher_title,
           c.code AS course_code, c.name AS course_name
    FROM workload w
    JOIN teacher t ON t.id = w.teacher_id
    JOIN course c ON c.id = w.course_id
"""


def list_workloads(teacher_id=None, course_id=None, semester=None, status=None, limit=None):
    where, params = [], []
    if teacher_id:
        where.append("w.teacher_id = ?")
        params.append(teacher_id)
    if course_id:
        where.append("w.course_id = ?")
        params.append(course_id)
    if semester:
        where.append("w.semester = ?")
        params.append(semester)
    if status:
        where.append("w.status = ?")
        params.append(status)
    sql = _WORKLOAD_SELECT
    if where:
        sql += " WHERE " + " AND ".join(where)
    sql += " ORDER BY w.semester DESC, t.code, c.code"
    if limit:
        sql += " LIMIT ?"
        params.append(int(limit))
    return _query(sql, params)


def get_workload(workload_id: int):
    return _query(_WORKLOAD_SELECT + " WHERE w.id = ?", (workload_id,), one=True)


def create_workload(teacher_id, course_id, semester, class_name, teach_hours, coefficient, note):
    return _execute(
        """INSERT INTO workload
           (teacher_id, course_id, semester, class_name, teach_hours, coefficient, status, note)
           VALUES (?, ?, ?, ?, ?, ?, 'draft', ?)""",
        (teacher_id, course_id, semester, class_name, teach_hours, coefficient, note),
    ).lastrowid


def update_workload(workload_id, teacher_id, course_id, semester, class_name, teach_hours, coefficient, note):
    _execute(
        """UPDATE workload
           SET teacher_id = ?, course_id = ?, semester = ?, class_name = ?,
               teach_hours = ?, coefficient = ?, status = 'draft',
               updated_at = datetime('now', 'localtime')
           WHERE id = ?""",
        (teacher_id, course_id, semester, class_name, teach_hours, coefficient, note, workload_id),
    )


def delete_workload(workload_id: int):
    _execute("DELETE FROM workload WHERE id = ?", (workload_id,))


def set_status(workload_id: int, status: str):
    _execute(
        "UPDATE workload SET status = ?, updated_at = datetime('now', 'localtime') WHERE id = ?",
        (status, workload_id),
    )


def add_log(workload_id: int, action: str, comment: str, operator: str):
    _execute(
        "INSERT INTO approval_log (workload_id, action, comment, operator) VALUES (?, ?, ?, ?)",
        (workload_id, action, comment, operator),
    )


def list_logs(workload_id: int):
    return _query(
        "SELECT * FROM approval_log WHERE workload_id = ? ORDER BY id DESC",
        (workload_id,),
    )


def list_pending():
    return _query(_WORKLOAD_SELECT + " WHERE w.status = 'pending' ORDER BY w.updated_at")


# ---------------------------------------------------------------- statistics

def _approved_filter(semester=None):
    where = ["w.status = 'approved'"]
    params = []
    if semester:
        where.append("w.semester = ?")
        params.append(semester)
    return " WHERE " + " AND ".join(where), params


def summary(semester=None):
    where, params = _approved_filter(semester)
    row = _query(
        f"""SELECT COUNT(*) AS record_count,
                   COALESCE(SUM(w.teach_hours), 0) AS hours,
                   COALESCE(SUM(w.teach_hours * w.coefficient), 0) AS workload
            FROM workload w{where}""",
        params,
        one=True,
    )
    return {
        "teacher_count": _query("SELECT COUNT(*) AS n FROM teacher", one=True)["n"],
        "course_count": _query("SELECT COUNT(*) AS n FROM course", one=True)["n"],
        "record_count": row["record_count"],
        "hours": row["hours"],
        "workload": row["workload"],
        "pending_count": _query("SELECT COUNT(*) AS n FROM workload WHERE status = 'pending'", one=True)["n"],
    }


def stats_by_teacher(semester=None):
    where, params = _approved_filter(semester)
    return _query(
        f"""SELECT t.code, t.name, t.title, t.department,
                   COUNT(w.id) AS record_count,
                   SUM(w.teach_hours) AS hours,
                   SUM(w.teach_hours * w.coefficient) AS workload
            FROM workload w
            JOIN teacher t ON t.id = w.teacher_id{where}
            GROUP BY w.teacher_id
            ORDER BY workload DESC""",
        params,
    )


def stats_by_course(semester=None):
    where, params = _approved_filter(semester)
    return _query(
        f"""SELECT c.code, c.name, c.credit,
                   COUNT(w.id) AS record_count,
                   SUM(w.teach_hours) AS hours,
                   SUM(w.teach_hours * w.coefficient) AS workload
            FROM workload w
            JOIN course c ON c.id = w.course_id{where}
            GROUP BY w.course_id
            ORDER BY workload DESC""",
        params,
    )


def stats_by_semester():
    return _query(
        """SELECT w.semester,
                  COUNT(w.id) AS record_count,
                  COUNT(DISTINCT w.teacher_id) AS teacher_count,
                  SUM(w.teach_hours) AS hours,
                  SUM(w.teach_hours * w.coefficient) AS workload
           FROM workload w
           WHERE w.status = 'approved'
           GROUP BY w.semester
           ORDER BY w.semester DESC"""
    )
