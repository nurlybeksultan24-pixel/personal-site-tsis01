/* Navigation: hamburger menu below 768 px and the footer year.
   Without this script the links simply stay visible. */
(function () {
  "use strict";

  function init() {
    var header = document.querySelector(".site-header");
    var toggle = document.querySelector(".nav-toggle");
    var nav = toggle ? document.getElementById(toggle.getAttribute("aria-controls")) : null;

    if (header && toggle && nav) {
      header.classList.add("nav-ready");

      var setOpen = function (open) {
        toggle.setAttribute("aria-expanded", open ? "true" : "false");
        nav.classList.toggle("is-open", open);
      };

      toggle.addEventListener("click", function () {
        setOpen(toggle.getAttribute("aria-expanded") !== "true");
      });

      /* Escape closes the menu and returns focus to the button. */
      document.addEventListener("keydown", function (event) {
        if (event.key === "Escape" && toggle.getAttribute("aria-expanded") === "true") {
          setOpen(false);
          toggle.focus();
        }
      });

      /* Close when switching to the desktop layout. */
      var wide = window.matchMedia("(min-width: 768px)");
      var onChange = function () {
        if (wide.matches) setOpen(false);
      };
      if (wide.addEventListener) wide.addEventListener("change", onChange);
    }

    var year = document.getElementById("year");
    if (year) year.textContent = String(new Date().getFullYear());
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
