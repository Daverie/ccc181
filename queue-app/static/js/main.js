// Served at /static/js/main.js and linked from templates/base.html.
// Customer ticket pages and the kitchen view refresh themselves every 5 seconds
// so people see status changes without tapping reload.
(function () {
  const ticketPage = document.querySelector(".ticket-page");
  const onKitchen = document.querySelector(".kitchen");
  const shouldRefresh =
    (ticketPage && ticketPage.dataset.refresh === "yes") || onKitchen;

  if (shouldRefresh) {
    setInterval(() => window.location.reload(), 5000);
  }
})();
