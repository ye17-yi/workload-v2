CREATE TABLE IF NOT EXISTS teacher (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    code TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL,
    title TEXT NOT NULL DEFAULT '',
    department TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
);

CREATE TABLE IF NOT EXISTS course (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    code TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL,
    credit REAL NOT NULL DEFAULT 0,
    hours INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
);

CREATE TABLE IF NOT EXISTS workload (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    teacher_id INTEGER NOT NULL REFERENCES teacher (id),
    course_id INTEGER NOT NULL REFERENCES course (id),
    semester TEXT NOT NULL,
    class_name TEXT NOT NULL DEFAULT '',
    teach_hours REAL NOT NULL,
    coefficient REAL NOT NULL DEFAULT 1.0,
    status TEXT NOT NULL DEFAULT 'draft'
        CHECK (status IN ('draft', 'pending', 'approved', 'rejected')),
    note TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
    updated_at TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
);

CREATE TABLE IF NOT EXISTS approval_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    workload_id INTEGER NOT NULL REFERENCES workload (id) ON DELETE CASCADE,
    action TEXT NOT NULL,
    comment TEXT NOT NULL DEFAULT '',
    operator TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
);

CREATE INDEX IF NOT EXISTS idx_workload_teacher ON workload (teacher_id);
CREATE INDEX IF NOT EXISTS idx_workload_course ON workload (course_id);
CREATE INDEX IF NOT EXISTS idx_workload_semester ON workload (semester);
CREATE INDEX IF NOT EXISTS idx_workload_status ON workload (status);
CREATE INDEX IF NOT EXISTS idx_log_workload ON approval_log (workload_id);
