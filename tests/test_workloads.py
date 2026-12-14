from workload_app import repository as repo


def test_workload_can_be_created_and_submitted(client, app):
    with app.app_context():
        teacher = repo.list_teachers()[0]
        course = repo.list_courses()[0]
    response = client.post("/workloads/new", data={
        "teacher_id": teacher["id"],
        "course_id": course["id"],
        "semester": "2026-2027-1",
        "class_name": "测试班",
        "teach_hours": "32",
        "coefficient": "1.2",
        "note": "测试记录",
    }, follow_redirects=True)
    assert response.status_code == 200
    assert "测试班" in response.get_data(as_text=True)

    with app.app_context():
        rows = repo.list_workloads(status="draft")
        assert rows
        wid = rows[0]["id"]

    response = client.post(f"/workloads/{wid}/submit", follow_redirects=True)
    assert response.status_code == 200
    with app.app_context():
        assert repo.get_workload(wid)["status"] == "pending"


def test_invalid_workload_is_rejected(client, app):
    with app.app_context():
        teacher = repo.list_teachers()[0]
        course = repo.list_courses()[0]
    response = client.post("/workloads/new", data={
        "teacher_id": teacher["id"],
        "course_id": course["id"],
        "semester": "2026-2027-1",
        "class_name": "测试班",
        "teach_hours": "0",
        "coefficient": "1",
        "note": "",
    })
    assert response.status_code == 400
    assert "授课学时" in response.get_data(as_text=True)
