/* Menu de l'accueil : onglets par catégorie, recherche, pages (2 rangées) avec points et balayage */
(function () {
  var grid = document.getElementById("menuGrid");
  if (!grid) return;
  var cards = Array.prototype.slice.call(grid.querySelectorAll(".pcard"));
  var tabs = document.querySelectorAll("#menuTabs .tab");
  var search = document.getElementById("menuSearch");
  var dots = document.getElementById("menuDots");
  var none = document.getElementById("menuNone");
  var prev = document.getElementById("menuPrev");
  var next = document.getElementById("menuNext");
  var cat = "all", page = 0, totalPages = 1;

  function perPage() {
    var cols = parseInt(getComputedStyle(grid).getPropertyValue("--cols"), 10) || 2;
    var rows = parseInt(getComputedStyle(grid).getPropertyValue("--rows"), 10) || 2;
    return cols * rows;                    // colonnes × rangées = plats par page
  }

  function filtered() {
    var q = (search.value || "").trim().toLowerCase();
    return cards.filter(function (c) {
      return (cat === "all" || c.dataset.cat === cat) && c.dataset.name.indexOf(q) !== -1;
    });
  }

  function render(direction) {
    var list = filtered(), size = perPage();
    var pages = Math.max(1, Math.ceil(list.length / size));
    if (page >= pages) page = pages - 1;
    cards.forEach(function (c) { c.hidden = true; });
    list.slice(page * size, page * size + size).forEach(function (c) { c.hidden = false; });
    none.hidden = list.length > 0 || cards.length === 0;
    prev.hidden = next.hidden = pages <= 1;          // flèches seulement s'il y a plusieurs pages
    prev.disabled = page === 0;
    next.disabled = page >= pages - 1;
    totalPages = pages;

    dots.innerHTML = "";
    if (pages > 1) {
      for (var i = 0; i < pages; i++) {
        var b = document.createElement("button");
        b.type = "button";
        b.className = "mdot" + (i === page ? " active" : "");
        b.setAttribute("aria-label", "Page " + (i + 1));
        b.dataset.page = i;
        dots.appendChild(b);
      }
    }
    if (direction) {
      grid.classList.remove("anim-next", "anim-prev");
      void grid.offsetWidth;
      grid.classList.add(direction);
    }
  }

  function go(p, dir) { page = p; render(dir); }

  tabs.forEach(function (t) {
    t.addEventListener("click", function () {
      tabs.forEach(function (x) { x.classList.remove("active"); });
      t.classList.add("active");
      cat = t.dataset.cat; page = 0; render("anim-next");
    });
  });
  prev.addEventListener("click", function () { if (page > 0) go(page - 1, "anim-prev"); });
  next.addEventListener("click", function () { if (page < totalPages - 1) go(page + 1, "anim-next"); });
  document.addEventListener("keydown", function (e) {          // flèches du clavier ← →
    if (/^(INPUT|SELECT|TEXTAREA)$/.test(e.target.tagName)) return;
    if (e.key === "ArrowLeft" && page > 0) go(page - 1, "anim-prev");
    if (e.key === "ArrowRight" && page < totalPages - 1) go(page + 1, "anim-next");
  });
  search.addEventListener("input", function () { page = 0; render(); });
  dots.addEventListener("click", function (e) {
    if (e.target.dataset.page === undefined) return;
    var p = parseInt(e.target.dataset.page, 10);
    go(p, p > page ? "anim-next" : "anim-prev");
  });

  // balayage au doigt (téléphone)
  var startX = null;
  grid.addEventListener("touchstart", function (e) { startX = e.touches[0].clientX; }, { passive: true });
  grid.addEventListener("touchend", function (e) {
    if (startX === null) return;
    var dx = e.changedTouches[0].clientX - startX; startX = null;
    var pages = Math.ceil(filtered().length / perPage());
    if (dx < -50 && page < pages - 1) go(page + 1, "anim-next");
    if (dx > 50 && page > 0) go(page - 1, "anim-prev");
  });
  window.addEventListener("resize", function () { render(); });

  render();
})();
