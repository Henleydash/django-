Chart.defaults.color = "#a1a1aa"; Chart.defaults.borderColor = "#2a2a30";
const data = JSON.parse(document.getElementById("charts-data").textContent);
const colors = ["#d97706", "#374151", "#9ca3af", "#fbbf24", "#6b7280", "#fcd34d"];
const labels = (a) => a.map((x) => x.label);
const values = (a) => a.map((x) => x.value);

new Chart(perDay, { type: "line",
  data: { labels: labels(data.per_day), datasets: [{ label: "FCFA", data: values(data.per_day), borderColor: "#d97706", tension: 0.3 }] } });
new Chart(byStatus, { type: "doughnut",
  data: { labels: labels(data.by_status), datasets: [{ data: values(data.by_status), backgroundColor: colors }] } });
new Chart(topDishes, { type: "bar",
  data: { labels: labels(data.top_dishes), datasets: [{ label: "Quantité", data: values(data.top_dishes), backgroundColor: "#d97706" }] },
  options: { indexAxis: "y" } });
new Chart(byCategory, { type: "pie",
  data: { labels: labels(data.by_category), datasets: [{ data: values(data.by_category), backgroundColor: colors }] } });
