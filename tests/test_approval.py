from workload_app import repository as repo


def _create_submitted(client, app):
    with app.app_context():
        teacher = repo.list_teachers()[0]
        course = repo.list_courses()[0]
    client.post("/workloads/new", data={
        "teacher_id": teacher["id"],
        "course_id": course["id"],
        "semester": "2026-2027-1",
        "class_name": "审核班",
        "teach_hours": "50",
        "coefficient": "1.0",
        "note": "",
    }, follow_redirects=True)
    with app.app_context():
        wid = repo.list_workloads(status="draft")[0]["id"]
    client.post(f"/workloads/{wid}/submit", follow_redirects=True)
    return wid


def test_approve_and_stats(client, app):
    wid = _create_submitted(client, app)
    response = client.post(f"/approvals/{wid}/approve", data={"comment": "同意"}, follow_redirects=True)
    assert response.status_code == 200
    with app.app_context():
        assert repo.get_workload(wid)["status"] == "approved"
        assert repo.summary()["record_count"] >= 1


def test_reject_and_resubmit(client, app):
    wid = _create_submitted(client, app)
    response = client.post(f"/approvals/{wid}/reject", data={"comment": "请补充"}, follow_redirects=True)
    assert response.status_code == 200
    with app.app_context():
        assert repo.get_workload(wid)["status"] == "rejected"

    response = client.post(f"/workloads/{wid}/submit", follow_redirects=True)
    assert response.status_code == 200
    with app.app_context():
        assert repo.get_workload(wid)["status"] == "pending"


def test_csv_export(client):
    response = client.get("/stats/export.csv")
    assert response.status_code == 200
    assert response.mimetype == "text/csv"
