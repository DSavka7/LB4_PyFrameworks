"use strict";

document.addEventListener("DOMContentLoaded", () => {
  // Flash dismiss
  document.querySelectorAll("[data-dismiss]").forEach(btn => {
    btn.addEventListener("click", () => btn.closest(".flash")?.remove());
  });

  // Loading state on forms with data-loading
  document.querySelectorAll("[data-loading]").forEach(form => {
    form.addEventListener("submit", () => {
      const submit = form.querySelector("button[type=submit]");
      submit?.classList.add("is-loading");
      submit?.setAttribute("disabled", "");
    });
  });
});
