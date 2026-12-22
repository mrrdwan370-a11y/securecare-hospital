/* Light / dark theme.
   The choice is stored twice: in a cookie so the server can render the right
   theme on the first paint, and in localStorage as a local copy. */
(function () {
  var KEY = "securecare-theme";
  var root = document.documentElement;

  function readCookie() {
    var match = document.cookie.match(/(?:^|;\s*)theme=([^;]+)/);
    return match ? decodeURIComponent(match[1]) : null;
  }

  function store(theme) {
    document.cookie = "theme=" + theme + ";path=/;max-age=" + 60 * 60 * 24 * 365 + ";samesite=Lax";
    try { window.localStorage.setItem(KEY, theme); } catch (e) { /* private mode */ }
  }

  function apply(theme) {
    root.setAttribute("data-bs-theme", theme);
    root.setAttribute("data-theme", theme);
    document.querySelectorAll("[data-theme-toggle]").forEach(function (btn) {
      btn.setAttribute("aria-pressed", theme === "dark" ? "true" : "false");
      var icon = btn.querySelector("i");
      if (icon) {
        icon.className = theme === "dark" ? "fa-solid fa-sun" : "fa-solid fa-moon";
      }
      btn.setAttribute("title", theme === "dark" ? "Light mode" : "Dark mode");
    });
  }

  var saved = readCookie();
  if (!saved) {
    try { saved = window.localStorage.getItem(KEY); } catch (e) { saved = null; }
    if (saved) { store(saved); }
  }
  // The server already rendered the theme from the cookie. Only override it
  // when a stored choice exists that the server did not see.
  if (saved === "dark" || saved === "light") {
    apply(saved);
  } else {
    apply(root.getAttribute("data-bs-theme") === "dark" ? "dark" : "light");
  }

  document.addEventListener("DOMContentLoaded", function () {
    apply(root.getAttribute("data-bs-theme") || "light");
    document.querySelectorAll("[data-theme-toggle]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        var next = root.getAttribute("data-bs-theme") === "dark" ? "light" : "dark";
        apply(next);
        store(next);
      });
    });
  });
})();
