// Adds a "Portfolio" link to the top bar, back to ramdevcm.github.io
(function () {
  var right = document.querySelector("#menu-bar .right-buttons");
  if (!right || right.querySelector(".home-link")) return;
  var a = document.createElement("a");
  a.className = "home-link";
  a.href = "https://ramdevcm.github.io/";
  a.title = "Back to Ramdev C M's portfolio";
  a.innerHTML = "<i>rcm</i><span>Portfolio</span>";
  right.insertBefore(a, right.firstChild);
})();
