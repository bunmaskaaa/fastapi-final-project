from fastapi import status


def test_register_and_login(client):
    # register
    resp = client.post(
        "/auth/register",
        json={
            "email": "test@example.com",
            "username": "tester",
            "password": "Password123!",
        },
    )
    assert resp.status_code == status.HTTP_201_CREATED
    data = resp.json()
    assert data["email"] == "test@example.com"
    assert "id" in data

    # login
    resp = client.post(
        "/auth/login",
        data={"username": "test@example.com", "password": "Password123!"},
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    assert resp.status_code == status.HTTP_200_OK
    token_data = resp.json()
    assert "access_token" in token_data
    assert token_data["token_type"] == "bearer"