document.addEventListener("DOMContentLoaded", () => {
  const headerRight = document.querySelector(".header-right");
  const user = JSON.parse(localStorage.getItem("user"));

  if (user && user.username) {
    headerRight.innerHTML = `
      <span style="color: #fff; margin-right: 1rem; display: flex; align-items: center;">Welcome, ${user.username}</span>
      <button class="btn logout">Logout</button>
    `;
    const logoutBtn = headerRight.querySelector(".logout");
    logoutBtn.addEventListener("click", () => {
      localStorage.removeItem("user");
      localStorage.removeItem("token");
      window.location.reload();
    });
  } else {
    // Relative paths based on current page location
    const loginPath = window.location.pathname.includes("/pages/") ? "login.html" : "pages/login.html";
    const registerPath = window.location.pathname.includes("/pages/") ? "register.html" : "pages/register.html";

    headerRight.innerHTML = `
      <a href="${loginPath}"><button class="btn login">Login</button></a>
      <a href="${registerPath}"><button class="btn register">Register</button></a>
    `;
  }
});