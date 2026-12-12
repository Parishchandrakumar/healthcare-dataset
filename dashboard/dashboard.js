const palette = ["#4f46e5", "#0891b2", "#14b8a6", "#f59e0b", "#ef4444", "#8b5cf6", "#ec4899", "#64748b"];

function formatNumber(value) {
  return new Intl.NumberFormat("en-US").format(value);
}

function formatCurrency(value) {
  return new Intl.NumberFormat("en-US", {
    style: "currency",
    currency: "USD",
    maximumFractionDigits: 0,
  }).format(value);
}

function makeBarChart(canvasId, labels, values, options = {}) {
  const ctx = document.getElementById(canvasId);
  return new Chart(ctx, {
    type: "bar",
    data: {
      labels,
      datasets: [{
        label: options.label || "Count",
        data: values,
        backgroundColor: options.colors || palette,
        borderRadius: 6,
      }],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      indexAxis: options.horizontal ? "y" : "x",
      plugins: {
        legend: { display: false },
      },
      scales: {
        x: { grid: { display: false } },
        y: { beginAtZero: true },
      },
    },
  });
}

function makeDoughnutChart(canvasId, labels, values) {
  return new Chart(document.getElementById(canvasId), {
    type: "doughnut",
    data: {
      labels,
      datasets: [{
        data: values,
        backgroundColor: palette,
        borderWidth: 2,
      }],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      cutout: "58%",
      plugins: {
        legend: {
          position: "bottom",
        },
      },
    },
  });
}

function makeLineChart(canvasId, labels, values) {
  return new Chart(document.getElementById(canvasId), {
    type: "line",
    data: {
      labels,
      datasets: [{
        label: "Admissions",
        data: values,
        borderColor: "#0891b2",
        backgroundColor: "rgba(8, 145, 178, 0.15)",
        fill: true,
        tension: 0.35,
        pointRadius: 3,
      }],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: { display: false },
      },
      scales: {
        y: { beginAtZero: true },
      },
    },
  });
}

async function loadDashboard() {
  const response = await fetch("dashboard_data.json");
  if (!response.ok) {
    throw new Error(`Could not load dashboard data: ${response.status}`);
  }
  const data = await response.json();

  const kpis = [
    ["Total Patients", formatNumber(data.kpis.total_patients)],
    ["Average Age", `${data.kpis.average_age} years`],
    ["Average Billing", formatCurrency(data.kpis.average_billing)],
    ["Average Length of Stay", `${data.kpis.average_stay} days`],
  ];
  document.getElementById("kpi-grid").innerHTML = kpis
    .map(([label, value]) => `<div class="kpi-card"><span>${label}</span><strong>${value}</strong></div>`)
    .join("");

  makeLineChart(
    "monthly-admissions",
    data.monthly_admissions.map((item) => item["Admission Month"]),
    data.monthly_admissions.map((item) => item.count),
  );
  makeBarChart(
    "medical-conditions",
    data.medical_conditions.map((item) => item.label),
    data.medical_conditions.map((item) => item.count),
  );
  makeDoughnutChart(
    "age-groups",
    data.age_groups.map((item) => item.label),
    data.age_groups.map((item) => item.count),
  );
  makeDoughnutChart(
    "admission-types",
    data.admission_types.map((item) => item.label),
    data.admission_types.map((item) => item.count),
  );
  makeDoughnutChart(
    "test-results",
    data.test_results.map((item) => item.label),
    data.test_results.map((item) => item.count),
  );
  makeBarChart(
    "billing-by-condition",
    data.billing_by_condition.map((item) => item.label),
    data.billing_by_condition.map((item) => item.value),
    { horizontal: true, label: "Average Billing" },
  );
  makeDoughnutChart(
    "insurance",
    data.insurance.map((item) => item.label),
    data.insurance.map((item) => item.count),
  );
  makeBarChart(
    "blood-types",
    data.blood_types.map((item) => item.label),
    data.blood_types.map((item) => item.count),
  );
  makeBarChart(
    "top-hospitals",
    data.top_hospitals.map((item) => item.label),
    data.top_hospitals.map((item) => item.count),
  );
}

document.getElementById("theme-toggle").addEventListener("click", () => {
  const isDark = document.documentElement.dataset.theme === "dark";
  document.documentElement.dataset.theme = isDark ? "light" : "dark";
  document.getElementById("theme-toggle").textContent = isDark ? "Dark mode" : "Light mode";
});

loadDashboard().catch((error) => {
  document.getElementById("kpi-grid").innerHTML =
    `<div class="kpi-card"><strong>${error.message}</strong></div>`;
});
