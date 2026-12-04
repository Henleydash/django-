/* Graphiques du tableau de bord (Chart.js fourni en local) */
(function () {
  var data = JSON.parse(document.getElementById("charts-data").textContent);
  var fmt = function (n) { return Number(n).toLocaleString("fr-FR") + " FCFA"; };

  Chart.defaults.font.family = "'Poppins', system-ui, sans-serif";
  Chart.defaults.color = "#9ca3af";
  Chart.defaults.borderColor = "#eef0f4";
  Chart.defaults.plugins.legend.display = false;

  var col = function (list, key) { return list.map(function (x) { return x[key]; }); };

  // 1) donut : chiffre d'affaires par catégorie
  new Chart(document.getElementById("catChart"), {
    type: "doughnut",
    data: { labels: col(data.categories, "label"),
            datasets: [{ data: col(data.categories, "value"), backgroundColor: col(data.categories, "color"), borderWidth: 0, hoverOffset: 4 }] },
    options: { maintainAspectRatio: false, cutout: "52%",
      plugins: { tooltip: { callbacks: { label: function (c) { return " " + c.label + " : " + fmt(c.parsed); } } } } }
  });

  // 2) barres horizontales : plats les plus vendus
  new Chart(document.getElementById("topChart"), {
    type: "bar",
    data: { labels: col(data.top, "label"),
            datasets: [{ data: col(data.top, "value"), backgroundColor: "#ec8a5a", borderRadius: 6, maxBarThickness: 18 }] },
    options: { indexAxis: "y", maintainAspectRatio: false,
      scales: { y: { grid: { display: false }, border: { display: false },
                     ticks: { callback: function (v) { var l = this.getLabelForValue(v); return l.length > 11 ? l.slice(0, 10) + "…" : l; } } },
                x: { beginAtZero: true, border: { display: false }, grid: { borderDash: [4, 4] }, ticks: { precision: 0 } } },
      plugins: { tooltip: { callbacks: { label: function (c) { return " " + c.parsed.x + " vendu(s)"; } } } } }
  });

  // 3) demi-cercle : statut des ventes
  new Chart(document.getElementById("statusChart"), {
    type: "doughnut",
    data: { labels: col(data.statuses, "label"),
            datasets: [{ data: col(data.statuses, "value"), backgroundColor: col(data.statuses, "color"), borderWidth: 0, hoverOffset: 3 }] },
    options: { maintainAspectRatio: false, rotation: -90, circumference: 180, cutout: "68%",
      plugins: { tooltip: { callbacks: { label: function (c) { return " " + c.label + " : " + c.parsed + " vente(s)"; } } } } }
  });

  // 4) courbe : chiffre d'affaires par jour
  new Chart(document.getElementById("revChart"), {
    type: "line",
    data: { labels: col(data.per_day, "label"),
            datasets: [{ data: col(data.per_day, "value"), borderColor: "#5b3a63", borderWidth: 2, tension: 0.4, pointRadius: 0, pointHoverRadius: 5, fill: true,
              backgroundColor: function (ctx) {
                var a = ctx.chart.chartArea; if (!a) return "rgba(91,58,99,.15)";
                var g = ctx.chart.ctx.createLinearGradient(0, a.top, 0, a.bottom);
                g.addColorStop(0, "rgba(91,58,99,.28)"); g.addColorStop(1, "rgba(91,58,99,0)"); return g; } }] },
    options: { maintainAspectRatio: false, interaction: { mode: "index", intersect: false },
      scales: { x: { grid: { display: false }, border: { display: false }, ticks: { maxTicksLimit: 8, maxRotation: 0 } },
                y: { beginAtZero: true, border: { display: false }, grid: { borderDash: [4, 4] },
                     ticks: { callback: function (v) { return v >= 1000 ? (v / 1000) + "k" : v; } } } },
      plugins: { tooltip: { callbacks: { label: function (c) { return " " + fmt(c.parsed.y); } } } } }
  });
})();
