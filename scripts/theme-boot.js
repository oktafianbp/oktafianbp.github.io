(function () {
  try {
    var saved = localStorage.getItem("obp-theme-v9");
    document.documentElement.dataset.theme = saved === "dark" ? "dark" : "light";
  } catch (_e) {
    document.documentElement.dataset.theme = "light";
  }
})();
