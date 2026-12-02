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

// Staff dashboard: reload every 5 seconds, unless someone is using the filter.
if (document.querySelector(".kitchen")) {
  setInterval(() => {
    if (document.activeElement && document.activeElement.tagName === "SELECT") return;
    window.location.reload();
  }, 5000);
}
