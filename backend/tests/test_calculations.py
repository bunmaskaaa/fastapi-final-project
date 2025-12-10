from fastapi import status


def get_auth_header(client):
    # register
    client.post(
        "/auth/register",
        json={
            "email": "calc@example.com",
            "username": "calcuser",
            "password": "Password123!",
        },
    )
    # login
    resp = client.post(
        "/auth/login",
        data={"username": "calc@example.com", "password": "Password123!"},
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    token = resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_create_pow_calculation(client):
    headers = get_auth_header(client)
    resp = client.post(
        "/calculations/",
        json={"operand1": 2, "operand2": 4, "operation": "pow"},
        headers=headers,
    )
    assert resp.status_code == status.HTTP_200_OK
    data = resp.json()
    assert data["result"] == 16
    assert data["operation"] == "pow"


def test_mod_zero_returns_400(client):
    headers = get_auth_header(client)
    resp = client.post(
        "/calculations/",
        json={"operand1": 10, "operand2": 0, "operation": "mod"},
        headers=headers,
    )
    assert resp.status_code == status.HTTP_400_BAD_REQUEST