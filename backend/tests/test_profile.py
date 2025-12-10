from fastapi import status


def register_and_login(client):
    # register
    resp = client.post(
        "/auth/register",
        json={
            "email": "profile@example.com",
            "username": "profile-user",
            "password": "Password123!",
        },
    )
    assert resp.status_code == status.HTTP_201_CREATED

    # login
    resp = client.post(
        "/auth/login",
        data={"username": "profile@example.com", "password": "Password123!"},
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    assert resp.status_code == status.HTTP_200_OK
    token = resp.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    return headers


def test_read_profile(client):
    headers = register_and_login(client)
    resp = client.get("/profile/me", headers=headers)
    assert resp.status_code == status.HTTP_200_OK
    data = resp.json()
    assert data["email"] == "profile@example.com"
    assert data["username"] == "profile-user"


def test_update_profile(client):
    headers = register_and_login(client)

    resp = client.put(
        "/profile/me",
        json={"username": "updated-user", "email": "updated@example.com"},
        headers=headers,
    )
    assert resp.status_code == status.HTTP_200_OK
    data = resp.json()
    assert data["username"] == "updated-user"
    assert data["email"] == "updated@example.com"

    # Ensure change persisted
    resp = client.get("/profile/me", headers=headers)
    data = resp.json()
    assert data["username"] == "updated-user"
    assert data["email"] == "updated@example.com"


def test_change_password_success(client):
    headers = register_and_login(client)

    resp = client.put(
        "/profile/me/password",
        json={"old_password": "Password123!", "new_password": "NewPassword456!"},
        headers=headers,
    )
    assert resp.status_code == status.HTTP_204_NO_CONTENT


def test_change_password_wrong_old(client):
    headers = register_and_login(client)

    resp = client.put(
        "/profile/me/password",
        json={"old_password": "WrongOld123!", "new_password": "Whatever123!"},
        headers=headers,
    )
    assert resp.status_code == status.HTTP_400_BAD_REQUEST