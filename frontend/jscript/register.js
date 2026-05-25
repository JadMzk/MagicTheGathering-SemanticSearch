function goHome() {
  window.location.href = "../index.html";
}

document.getElementById("register-form").addEventListener("submit", async (e) => {
  e.preventDefault();

  const username = document.getElementById("username").value.trim();
  const password = document.getElementById("password").value.trim();

  if (!username || !password) {
    alert("Please fill in all fields!");
    return;
  }

  // Validation côté client
  if (password.length < 6) {
    alert("Password too short, must contain more than 6 characters");
    return;
  }

  try {
    const response = await fetch(`${API_URL}/register`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ username, password })
    });

    const data = await response.json();
    console.log("API Response:", data);

    if (!response.ok || data.status !== "success") {
      // Si l'API renvoie une erreur liée au mot de passe
      if (data.message && data.message.toLowerCase().includes("password")) {
        alert("Password too short, must contain more than 6 characters");
      } else {
        alert("Error: " + (data.message || "Registration failed"));
      }
      return;
    }

    // If registration succeeds, redirect to login
    alert("Registration successful! You can now sign in.");
    window.location.href = "login.html";

  } catch (err) {
    console.error(err);
    alert("Unable to contact the API.");
  }
});