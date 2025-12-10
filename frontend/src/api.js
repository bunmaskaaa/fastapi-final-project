import axios from "axios";

const API_BASE_URL = "http://127.0.0.1:8000";

const apiClient = axios.create({
  baseURL: API_BASE_URL,
});

// Helper to set/remove token
export function setAuthToken(token) {
  if (token) {
    apiClient.defaults.headers.common["Authorization"] = `Bearer ${token}`;
  } else {
    delete apiClient.defaults.headers.common["Authorization"];
  }
}

// ---------- AUTH ----------

export async function registerUser({ email, username, password }) {
  const response = await apiClient.post("/auth/register", {
    email,
    username,
    password,
  });
  return response.data;
}

export async function loginUser({ email, password }) {
  // Backend expects OAuth2PasswordRequestForm, i.e. form-encoded with "username" as email
  const params = new URLSearchParams();
  params.append("username", email);
  params.append("password", password);

  const response = await apiClient.post("/auth/login", params, {
    headers: {
      "Content-Type": "application/x-www-form-urlencoded",
    },
  });
  return response.data; // should contain access_token, token_type
}

// ---------- PROFILE ----------

export async function getProfile() {
  const response = await apiClient.get("/profile/me");
  return response.data;
}

export async function updateProfile({ email, username }) {
  const payload = {};
  if (email !== undefined && email !== "") payload.email = email;
  if (username !== undefined && username !== "") payload.username = username;

  const response = await apiClient.put("/profile/me", payload);
  return response.data;
}

export async function changePassword({ currentPassword, newPassword }) {
  await apiClient.post("/profile/change-password", {
    current_password: currentPassword,
    new_password: newPassword,
  });
}