from fastapi import status


def get_auth_header(client):
    client.post(
        "/auth/register",
        json={
            "email": "report@example.com",
            "username": "reportuser",
            "password": "Password123!",
        },
    )
    resp = client.post(
        "/auth/login",
        data={"username": "report@example.com", "password": "Password123!"},
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    token = resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_report_summary(client):
    headers = get_auth_header(client)

    # no calcs yet
    resp = client.get("/reports/summary", headers=headers)
    assert resp.status_code == status.HTTP_200_OK
    data = resp.json()
    assert data["total_calculations"] == 0

    # create some calcs
    client.post(
        "/calculations/",
        json={"operand1": 2, "operand2": 3, "operation": "add"},
        headers=headers,
    )
    client.post(
        "/calculations/",
        json={"operand1": 2, "operand2": 3, "operation": "pow"},
        headers=headers,
    )
    client.post(
        "/calculations/",
        json={"operand1": 10, "operand2": 3, "operation": "mod"},
        headers=headers,
    )

    resp = client.get("/reports/summary", headers=headers)
    assert resp.status_code == status.HTTP_200_OK
    data = resp.json()
    assert data["total_calculations"] == 3
    assert data["most_used_operation"] in ["add", "pow", "mod"]