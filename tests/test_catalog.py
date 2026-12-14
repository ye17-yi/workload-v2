from workload_app import repository as repo


def test_home_and_catalog_pages(client):
    for path in ("/", "/teachers", "/courses", "/workloads", "/approvals", "/stats"):
        response = client.get(path)
        assert response.status_code == 200


def test_create_teacher_and_reject_duplicate(client):
    response = client.post("/teachers/new", data={
        "code": "T900", "name": "测试教师", "title": "讲师", "department": "测试学院",
    }, follow_redirects=True)
    assert response.status_code == 200
    assert "测试教师" in response.get_data(as_text=True)

    response = client.post("/teachers/new", data={
        "code": "T900", "name": "重复教师", "title": "讲师", "department": "测试学院",
    })
    assert response.status_code == 400
    assert "已存在" in response.get_data(as_text=True)


def test_create_course_and_validation(client):
    response = client.post("/courses/new", data={
        "code": "TS900", "name": "测试课程", "credit": "3", "hours": "48",
    }, follow_redirects=True)
    assert response.status_code == 200
    assert "测试课程" in response.get_data(as_text=True)

    response = client.post("/courses/new", data={
        "code": "TS901", "name": "坏课程", "credit": "-1", "hours": "48",
    })
    assert response.status_code == 400
    assert "学分" in response.get_data(as_text=True)
