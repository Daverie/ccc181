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

// Order form: the - and + buttons step each quantity, and the running total updates.
const orderForm = document.getElementById("join-form");
if (orderForm) {
  const inputs = [...orderForm.querySelectorAll("input.qty")];
  const countEl = document.getElementById("order-count");
  const totalEl = document.getElementById("order-total");

  const quantity = (input) => {
    const n = parseInt(input.value, 10);
    return Number.isNaN(n) ? 0 : Math.min(Math.max(n, 0), 20);
  };

  function updateSummary() {
    let items = 0, total = 0;
    inputs.forEach((input) => {
      const qty = quantity(input);
      items += qty;
      total += qty * Number(input.dataset.price);
    });
    countEl.textContent = "Your order: " + items + (items === 1 ? " item" : " items");
    totalEl.textContent = "₱" + total;
  }

  orderForm.querySelectorAll(".qty-step").forEach((button) => {
    button.addEventListener("click", () => {
      const input = document.getElementById(button.dataset.target);
      input.value = Math.min(Math.max(quantity(input) + Number(button.dataset.step), 0), 20);
      updateSummary();
    });
  });
  inputs.forEach((input) => input.addEventListener("input", updateSummary));
  updateSummary();
}

// Hard deletes cannot be undone, so ask first.
document.querySelectorAll("form[data-confirm]").forEach((form) => {
  form.addEventListener("submit", (event) => {
    if (!confirm(form.dataset.confirm)) event.preventDefault();
  });
});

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
