// Served at /static/js/main.js and linked from templates/base.html.

// 8a. Stop double ordering: after the first submit, disable the button so an
// impatient second tap cannot create a second order.
const joinForm = document.getElementById("join-form");
if (joinForm) {
  const button = joinForm.querySelector("button[type=submit]");
  const originalText = button.textContent;
  joinForm.addEventListener("submit", () => {
    button.disabled = true;
    button.textContent = "Placing your order…";
  });
  // If the person comes back with the Back button, the page may be restored
  // from cache with the button still disabled.
  window.addEventListener("pageshow", (event) => {
    if (event.persisted) {
      button.disabled = false;
      button.textContent = originalText;
    }
  });
}

// Staff dashboard: reload every 5 seconds, but never while a control has keyboard
// focus. A reload would throw the focus back to the top of the page, and a keyboard
// or screen-reader user would lose their place.
if (document.querySelector(".kitchen")) {
  setInterval(() => {
    const active = document.activeElement;
    if (active && active !== document.body) return;
    window.location.reload();
  }, 5000);
}

// After a failed submit, move focus to the first problem so keyboard and
// screen-reader users land on it instead of at the top of the page.
const firstProblem = document.querySelector(".is-invalid") || document.getElementById("items-error");
if (firstProblem) {
  if (!firstProblem.matches("input, select, textarea, button")) firstProblem.setAttribute("tabindex", "-1");
  firstProblem.focus();
}
