import { useState, useEffect } from "react";
import "./App.css";

const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000";

function App() {
  const [status, setStatus] = useState("Not Found");
  const [backendUrl] = useState(API_BASE_URL);

  // Register form
  const [regEmail, setRegEmail] = useState("test@example.com");
  const [regUsername, setRegUsername] = useState("tester");
  const [regPassword, setRegPassword] = useState("Password123!");

  // Login form
  const [loginEmail, setLoginEmail] = useState("test@example.com");
  const [loginPassword, setLoginPassword] = useState("Password123!");

  // Auth + feature state
  const [token, setToken] = useState(null);
  const [profile, setProfile] = useState(null);
  const [report, setReport] = useState(null);

  // Calculation form
  const [op1, setOp1] = useState("2");
  const [op2, setOp2] = useState("4");
  const [operation, setOperation] = useState("pow");
  const [calcResult, setCalcResult] = useState(null);

  // On first load, try to pull existing token from localStorage
  useEffect(() => {
    const saved = window.localStorage.getItem("fp_token");
    if (saved) {
      setToken(saved);
      setStatus("Token loaded from storage");
      // Optionally auto-load profile/report
      loadProfile(saved);
      loadReport(saved);
    }
  }, []);

  // Helper: common fetch wrapper with error handling
  async function safeFetch(url, options = {}) {
    try {
      const resp = await fetch(url, options);
      if (!resp.ok) {
        const text = await resp.text();
        throw new Error(`HTTP ${resp.status}: ${text || resp.statusText}`);
      }
      const contentType = resp.headers.get("content-type") || "";
      if (contentType.includes("application/json")) {
        return await resp.json();
      }
      return await resp.text();
    } catch (err) {
      console.error("Request failed:", err);
      throw err;
    }
  }

  // ---------- Auth ----------

  async function handleRegister(e) {
    e.preventDefault();
    setStatus("Registering...");

    try {
      const data = await safeFetch(`${API_BASE_URL}/auth/auth/register`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          email: regEmail,
          username: regUsername,
          password: regPassword,
        }),
      });

      setStatus(`Register success for ${data.email}`);
    } catch (err) {
      setStatus(`Register failed: ${err.message}`);
    }
  }

  async function handleLogin(e) {
    e.preventDefault();
    setStatus("Logging in...");

    try {
      const body = new URLSearchParams();
      // Backend login uses OAuth2PasswordRequestForm -> "username" field for email
      body.append("username", loginEmail);
      body.append("password", loginPassword);

      const data = await safeFetch(`${API_BASE_URL}/auth/auth/login`, {
        method: "POST",
        headers: { "Content-Type": "application/x-www-form-urlencoded" },
        body,
      });

      if (!data.access_token) {
        throw new Error("No access_token in response");
      }

      window.localStorage.setItem("fp_token", data.access_token);
      setToken(data.access_token);
      setStatus("Login successful. Token stored.");

      // Load profile + report right after login
      await loadProfile(data.access_token);
      await loadReport(data.access_token);
    } catch (err) {
      setStatus(`Login failed: ${err.message}`);
    }
  }

  // ---------- Profile & Report ----------

  async function loadProfile(currentToken = token) {
    if (!currentToken) {
      setStatus("No token set. Please login first.");
      return;
    }
    setStatus("Loading profile...");

    try {
      const data = await safeFetch(`${API_BASE_URL}/profile/profile/me`, {
        method: "GET",
        headers: {
          Authorization: `Bearer ${currentToken}`,
        },
      });
      setProfile(data);
      setStatus("Profile loaded.");
    } catch (err) {
      setStatus(`Load profile failed: ${err.message}`);
    }
  }

  async function loadReport(currentToken = token) {
    if (!currentToken) {
      setStatus("No token set. Please login first.");
      return;
    }
    setStatus("Loading usage summary...");

    try {
      const data = await safeFetch(
        `${API_BASE_URL}/reports/reports/summary`,
        {
          method: "GET",
          headers: {
            Authorization: `Bearer ${currentToken}`,
          },
        }
      );
      setReport(data);
      setStatus("Usage summary loaded.");
    } catch (err) {
      setStatus(`Load summary failed: ${err.message}`);
    }
  }

  // ---------- Calculations ----------

  async function handleCreateCalculation(e) {
    e.preventDefault();
    if (!token) {
      setStatus("Please login first.");
      return;
    }
    setStatus("Creating calculation...");

    try {
      const data = await safeFetch(
        `${API_BASE_URL}/calculations/calculations`,
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            Authorization: `Bearer ${token}`,
          },
          body: JSON.stringify({
            operand1: parseFloat(op1),
            operand2: parseFloat(op2),
            operation,
          }),
        }
      );

      setCalcResult(data);
      setStatus("Calculation created.");
      // refresh report to reflect usage
      await loadReport(token);
    } catch (err) {
      setStatus(`Create calculation failed: ${err.message}`);
    }
  }

  function handleLogout() {
    window.localStorage.removeItem("fp_token");
    setToken(null);
    setProfile(null);
    setReport(null);
    setCalcResult(null);
    setStatus("Logged out.");
  }

  return (
    <div
      style={{
        minHeight: "100vh",
        backgroundColor: "#121212",
        color: "#f5f5f5",
        padding: "2rem",
        fontFamily: "system-ui, -apple-system, BlinkMacSystemFont, sans-serif",
      }}
    >
      <h1 style={{ fontSize: "2.5rem", marginBottom: "0.5rem" }}>
        FastAPI Calculator – Final Project
      </h1>

      <p style={{ fontSize: "0.9rem", marginBottom: "0.5rem" }}>
        Backend: <code>{backendUrl}</code>
      </p>

      <input
        type="text"
        readOnly
        value={status}
        style={{
          width: "100%",
          padding: "0.5rem 0.75rem",
          marginBottom: "1.5rem",
          borderRadius: "4px",
          border: "1px solid #444",
          backgroundColor: "#1f1f1f",
          color: "#f5f5f5",
        }}
      />

      <div
        style={{
          display: "grid",
          gridTemplateColumns: "repeat(auto-fit, minmax(260px, 1fr))",
          gap: "1.5rem",
          marginBottom: "2rem",
        }}
      >
        {/* Register Card */}
        <div
          style={{
            border: "1px solid #444",
            borderRadius: "8px",
            padding: "1rem 1.25rem",
          }}
        >
          <h2 style={{ marginBottom: "0.75rem" }}>Register</h2>
          <form onSubmit={handleRegister}>
            <label style={{ fontSize: "0.85rem" }}>Email</label>
            <input
              type="email"
              value={regEmail}
              onChange={(e) => setRegEmail(e.target.value)}
              required
              style={{
                width: "100%",
                marginBottom: "0.5rem",
                padding: "0.4rem 0.6rem",
                borderRadius: "4px",
                border: "1px solid #555",
                backgroundColor: "#1f1f1f",
                color: "#f5f5f5",
              }}
            />

            <label style={{ fontSize: "0.85rem" }}>Username</label>
            <input
              type="text"
              value={regUsername}
              onChange={(e) => setRegUsername(e.target.value)}
              required
              style={{
                width: "100%",
                marginBottom: "0.5rem",
                padding: "0.4rem 0.6rem",
                borderRadius: "4px",
                border: "1px solid #555",
                backgroundColor: "#1f1f1f",
                color: "#f5f5f5",
              }}
            />

            <label style={{ fontSize: "0.85rem" }}>Password</label>
            <input
              type="password"
              value={regPassword}
              onChange={(e) => setRegPassword(e.target.value)}
              required
              style={{
                width: "100%",
                marginBottom: "0.75rem",
                padding: "0.4rem 0.6rem",
                borderRadius: "4px",
                border: "1px solid #555",
                backgroundColor: "#1f1f1f",
                color: "#f5f5f5",
              }}
            />

            <button
              type="submit"
              style={{
                width: "100%",
                padding: "0.5rem 0.75rem",
                borderRadius: "4px",
                border: "none",
                backgroundColor: "#2563eb",
                color: "white",
                cursor: "pointer",
              }}
            >
              Register
            </button>
          </form>
        </div>

        {/* Login Card */}
        <div
          style={{
            border: "1px solid #444",
            borderRadius: "8px",
            padding: "1rem 1.25rem",
          }}
        >
          <h2 style={{ marginBottom: "0.75rem" }}>Login</h2>
          <form onSubmit={handleLogin}>
            <label style={{ fontSize: "0.85rem" }}>Email</label>
            <input
              type="email"
              value={loginEmail}
              onChange={(e) => setLoginEmail(e.target.value)}
              required
              style={{
                width: "100%",
                marginBottom: "0.5rem",
                padding: "0.4rem 0.6rem",
                borderRadius: "4px",
                border: "1px solid #555",
                backgroundColor: "#1f1f1f",
                color: "#f5f5f5",
              }}
            />

            <label style={{ fontSize: "0.85rem" }}>Password</label>
            <input
              type="password"
              value={loginPassword}
              onChange={(e) => setLoginPassword(e.target.value)}
              required
              style={{
                width: "100%",
                marginBottom: "0.75rem",
                padding: "0.4rem 0.6rem",
                borderRadius: "4px",
                border: "1px solid #555",
                backgroundColor: "#1f1f1f",
                color: "#f5f5f5",
              }}
            />

            <button
              type="submit"
              style={{
                width: "100%",
                padding: "0.5rem 0.75rem",
                borderRadius: "4px",
                border: "none",
                backgroundColor: "#22c55e",
                color: "black",
                cursor: "pointer",
                marginBottom: "0.5rem",
              }}
            >
              Login
            </button>
          </form>

          {token && (
            <button
              onClick={handleLogout}
              style={{
                width: "100%",
                padding: "0.4rem 0.75rem",
                borderRadius: "4px",
                border: "1px solid #555",
                backgroundColor: "#1f2937",
                color: "#f5f5f5",
                cursor: "pointer",
                fontSize: "0.85rem",
              }}
            >
              Logout
            </button>
          )}
        </div>
      </div>

      {/* Authenticated Area */}
      {token && (
        <>
          <div
            style={{
              display: "grid",
              gridTemplateColumns: "repeat(auto-fit, minmax(260px, 1fr))",
              gap: "1.5rem",
              marginBottom: "2rem",
            }}
          >
            {/* Profile Card */}
            <div
              style={{
                border: "1px solid #444",
                borderRadius: "8px",
                padding: "1rem 1.25rem",
              }}
            >
              <div
                style={{
                  display: "flex",
                  justifyContent: "space-between",
                  alignItems: "center",
                  marginBottom: "0.75rem",
                }}
              >
                <h2>Profile</h2>
                <button
                  onClick={() => loadProfile()}
                  style={{
                    padding: "0.25rem 0.6rem",
                    fontSize: "0.8rem",
                    borderRadius: "4px",
                    border: "1px solid #555",
                    backgroundColor: "#1f2937",
                    color: "#f5f5f5",
                    cursor: "pointer",
                  }}
                >
                  Refresh
                </button>
              </div>
              {profile ? (
                <pre
                  style={{
                    backgroundColor: "#111827",
                    padding: "0.75rem",
                    borderRadius: "4px",
                    fontSize: "0.8rem",
                    overflowX: "auto",
                  }}
                >
{JSON.stringify(profile, null, 2)}
                </pre>
              ) : (
                <p style={{ fontSize: "0.9rem" }}>
                  No profile loaded yet. Click Refresh.
                </p>
              )}
            </div>

            {/* Report Card */}
            <div
              style={{
                border: "1px solid #444",
                borderRadius: "8px",
                padding: "1rem 1.25rem",
              }}
            >
              <div
                style={{
                  display: "flex",
                  justifyContent: "space-between",
                  alignItems: "center",
                  marginBottom: "0.75rem",
                }}
              >
                <h2>Usage Summary</h2>
                <button
                  onClick={() => loadReport()}
                  style={{
                    padding: "0.25rem 0.6rem",
                    fontSize: "0.8rem",
                    borderRadius: "4px",
                    border: "1px solid #555",
                    backgroundColor: "#1f2937",
                    color: "#f5f5f5",
                    cursor: "pointer",
                  }}
                >
                  Refresh
                </button>
              </div>
              {report ? (
                <pre
                  style={{
                    backgroundColor: "#111827",
                    padding: "0.75rem",
                    borderRadius: "4px",
                    fontSize: "0.8rem",
                    overflowX: "auto",
                  }}
                >
{JSON.stringify(report, null, 2)}
                </pre>
              ) : (
                <p style={{ fontSize: "0.9rem" }}>
                  No summary loaded yet. Click Refresh.
                </p>
              )}
            </div>
          </div>

          {/* Calculation Card */}
          <div
            style={{
              border: "1px solid #444",
              borderRadius: "8px",
              padding: "1rem 1.25rem",
              marginBottom: "2rem",
            }}
          >
            <h2 style={{ marginBottom: "0.75rem" }}>
              Create Advanced Calculation
            </h2>
            <form
              onSubmit={handleCreateCalculation}
              style={{
                display: "grid",
                gridTemplateColumns: "repeat(auto-fit, minmax(140px, 1fr))",
                gap: "0.75rem",
                alignItems: "end",
              }}
            >
              <div>
                <label style={{ fontSize: "0.85rem" }}>Operand 1</label>
                <input
                  type="number"
                  value={op1}
                  onChange={(e) => setOp1(e.target.value)}
                  style={{
                    width: "100%",
                    padding: "0.4rem 0.6rem",
                    borderRadius: "4px",
                    border: "1px solid #555",
                    backgroundColor: "#1f1f1f",
                    color: "#f5f5f5",
                  }}
                />
              </div>

              <div>
                <label style={{ fontSize: "0.85rem" }}>Operand 2</label>
                <input
                  type="number"
                  value={op2}
                  onChange={(e) => setOp2(e.target.value)}
                  style={{
                    width: "100%",
                    padding: "0.4rem 0.6rem",
                    borderRadius: "4px",
                    border: "1px solid #555",
                    backgroundColor: "#1f1f1f",
                    color: "#f5f5f5",
                  }}
                />
              </div>

              <div>
                <label style={{ fontSize: "0.85rem" }}>Operation</label>
                <select
                  value={operation}
                  onChange={(e) => setOperation(e.target.value)}
                  style={{
                    width: "100%",
                    padding: "0.4rem 0.6rem",
                    borderRadius: "4px",
                    border: "1px solid #555",
                    backgroundColor: "#1f1f1f",
                    color: "#f5f5f5",
                  }}
                >
                  <option value="add">add</option>
                  <option value="sub">sub</option>
                  <option value="mul">mul</option>
                  <option value="div">div</option>
                  <option value="mod">mod</option>
                  <option value="pow">pow</option>
                </select>
              </div>

              <button
                type="submit"
                style={{
                  padding: "0.5rem 0.75rem",
                  borderRadius: "4px",
                  border: "none",
                  backgroundColor: "#f59e0b",
                  color: "black",
                  cursor: "pointer",
                  marginTop: "0.5rem",
                }}
              >
                Compute
              </button>
            </form>

            {calcResult && (
              <pre
                style={{
                  backgroundColor: "#111827",
                  padding: "0.75rem",
                  borderRadius: "4px",
                  fontSize: "0.8rem",
                  overflowX: "auto",
                  marginTop: "1rem",
                }}
              >
{JSON.stringify(calcResult, null, 2)}
              </pre>
            )}
          </div>
        </>
      )}
    </div>
  );
}

export default App;