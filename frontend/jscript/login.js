function goHome() {
  window.location.href = "../index.html";
}

document.addEventListener("DOMContentLoaded", () => {
  const form = document.getElementById("login-form");
  if (!form) {
    console.error("Form not found!");
    return;
  }

  form.addEventListener("submit", loginUser);

  async function loginUser(event) {
    event.preventDefault();

    const username = document.getElementById("username").value.trim();
    const password = document.getElementById("password").value.trim();

    if (!username || !password) {
      alert("Please fill in all fields!");
      return;
    }

    try {
      const response = await fetch(`${API_URL}/login`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ username, password })
      });

      const data = await response.json();
      console.log("API Response:", data);

      if (!response.ok || data.status !== "success") {
        alert("Username or password wrong");
        return;
      }

      localStorage.setItem("token", data.access_token);
      localStorage.setItem("user", JSON.stringify(data.user_data));

      alert("Login successful!");
      window.location.href = "../index.html";

    } catch (err) {
      console.error(err);
      alert("Unable to contact the API.");
    }
  }
});