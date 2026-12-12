const DATA_PATH = "../backend/outputs/";
const CHART_COLORS = ["#0c8b82", "#4775d1", "#e4a449", "#9868c2", "#db6d74", "#45a4bc"];
const charts = {};
let visualizationData;
let businessData;

const numberFormat = new Intl.NumberFormat("en-US");
const decimalFormat = new Intl.NumberFormat("en-US", { maximumFractionDigits: 2 });
const amountFormat = new Intl.NumberFormat("en-US", { maximumFractionDigits: 0 });

function formatNumber(value) {
  return numberFormat.format(value);
}

function formatAmount(value) {
  return value == null ? "Not available" : amountFormat.format(value);
}

function formatPercent(value) {
  return `${decimalFormat.format(value)}%`;
}

function textElement(tag, className, value) {
  const element = document.createElement(tag);
  if (className) element.className = className;
  element.textContent = value;
  return element;
}

function addKpi(label, value, note, color) {
  const card = textElement("article", "kpi-card", "");
  card.style.setProperty("--accent", color);
  card.append(textElement("span", "kpi-label", label));
  card.append(textElement("strong", "kpi-value", value));
  card.append(textElement("span", "kpi-footnote", note));
  document.getElementById("kpi-grid").append(card);
}

function renderKpis(kpis) {
  const grid = document.getElementById("kpi-grid");
  grid.replaceChildren();
  addKpi("Total admissions", formatNumber(kpis.total_admissions), "Cleaned records", "#0c8b82");
  addKpi("Average age", `${decimalFormat.format(kpis.average_age_years)} yrs`, "Across admission records", "#4775d1");
  addKpi("Average billed amount", formatAmount(kpis.average_billing_amount), "Source currency unspecified", "#e4a449");
  addKpi("Average length of stay", `${decimalFormat.format(kpis.average_length_of_stay_days)} days`, "Derived from admission dates", "#9868c2");
  addKpi("Abnormal test results", formatPercent(kpis.abnormal_test_result_pct), `${formatNumber(kpis.abnormal_test_result_records)} records`, "#db6d74");

  document.getElementById("date-range").textContent =
    `Admission dates ${kpis.admission_date_start} – ${kpis.admission_date_end} · ${formatNumber(kpis.total_admissions)} records`;
}

function renderInsights() {
  const answers = businessData.business_question_answers;
  const condition = answers.condition_medication_and_test_results.most_common_condition;
  const ageGroup = answers.patient_demographics.most_common_age_group;
  const billingByCondition = visualizationData.charts.billing_by_condition;
  const highestBillingCondition = billingByCondition.reduce((highest, current) =>
    current.mean_billing_amount > highest.mean_billing_amount ? current : highest
  );
  const insights = [
    {
      label: "Most frequent condition",
      value: condition["Medical Condition"],
      context: `${formatNumber(condition.admissions)} admissions · ${formatPercent(condition.share_pct)} of records`,
    },
    {
      label: "Largest age group",
      value: ageGroup.label,
      context: `${formatNumber(ageGroup.count)} admissions · ${formatPercent(ageGroup.share_pct)}`,
    },
    {
      label: "Highest mean billing by condition",
      value: highestBillingCondition["Medical Condition"],
      context: `${formatAmount(highestBillingCondition.mean_billing_amount)} · currency unspecified`,
    },
  ];
  const grid = document.getElementById("insight-grid");
  grid.replaceChildren();
  for (const insight of insights) {
    const card = textElement("article", "insight-card", "");
    card.append(textElement("span", "insight-label", insight.label));
    card.append(textElement("strong", "insight-value", insight.value));
    card.append(textElement("span", "insight-context", insight.context));
    grid.append(card);
  }
}

function chartTheme() {
  const dark = document.documentElement.dataset.theme === "dark";
  return {
    text: dark ? "#c1d0d8" : "#6b7c8c",
    grid: dark ? "#2b414d" : "#e8eef2",
    tooltip: dark ? "#203640" : "#122b3a",
  };
}

function chartOptions({ horizontal = false, stacked = false, percent = false } = {}) {
  const theme = chartTheme();
  return {
    responsive: true,
    maintainAspectRatio: false,
    interaction: { intersect: false, mode: "index" },
    plugins: {
      legend: {
        display: stacked,
        position: "bottom",
        labels: { color: theme.text, boxWidth: 9, boxHeight: 9, usePointStyle: true, font: { size: 9 } },
      },
      tooltip: {
        backgroundColor: theme.tooltip,
        padding: 10,
        titleFont: { size: 10 },
        bodyFont: { size: 10 },
        callbacks: percent ? {
          label: (context) => `${context.dataset.label}: ${formatPercent(context.raw)}`,
        } : undefined,
      },
    },
    scales: {
      x: {
        stacked,
        beginAtZero: horizontal,
        grid: horizontal ? { color: theme.grid } : { display: false },
        ticks: {
          color: theme.text,
          font: { size: 9 },
          maxRotation: horizontal ? 0 : 35,
          minRotation: 0,
          callback: horizontal
            ? (value) => percent ? `${value}%` : formatNumber(value)
            : undefined,
        },
      },
      y: {
        stacked,
        beginAtZero: !horizontal,
        grid: horizontal ? { display: false } : { color: theme.grid },
        ticks: {
          color: theme.text,
          font: { size: 9 },
          callback: horizontal
            ? undefined
            : (value) => percent ? `${value}%` : formatNumber(value),
        },
      },
    },
    indexAxis: horizontal ? "y" : "x",
  };
}

function replaceChart(id, config) {
  if (charts[id]) charts[id].destroy();
  const canvas = document.getElementById(id);
  charts[id] = new Chart(canvas, config);
}

function barConfig(labels, values, label, options = {}) {
  return {
    type: "bar",
    data: {
      labels,
      datasets: [{
        label,
        data: values,
        backgroundColor: labels.map((_, index) => CHART_COLORS[index % CHART_COLORS.length]),
        borderRadius: 4,
        maxBarThickness: 26,
      }],
    },
    options: chartOptions(options),
  };
}

function doughnutConfig(labels, values) {
  return {
    type: "doughnut",
    data: {
      labels,
      datasets: [{
        data: values,
        backgroundColor: labels.map((_, index) => CHART_COLORS[index % CHART_COLORS.length]),
        borderWidth: 2,
        borderColor: document.documentElement.dataset.theme === "dark" ? "#172833" : "#ffffff",
      }],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      cutout: "62%",
      plugins: {
        legend: {
          position: "bottom",
          labels: { color: chartTheme().text, boxWidth: 9, boxHeight: 9, usePointStyle: true, font: { size: 9 } },
        },
        tooltip: { backgroundColor: chartTheme().tooltip, padding: 10 },
      },
    },
  };
}

function renderTrend() {
  const selectedYear = document.getElementById("year-filter").value;
  const rows = visualizationData.charts.admissions_by_month.filter((row) =>
    selectedYear === "all" || row["Admission Month"].startsWith(`${selectedYear}-`)
  );
  replaceChart("trend-chart", {
    type: "line",
    data: {
      labels: rows.map((row) => row["Admission Month"]),
      datasets: [{
        label: "Admission records",
        data: rows.map((row) => row.admissions),
        borderColor: "#0c8b82",
        backgroundColor: "rgba(12, 139, 130, 0.12)",
        fill: true,
        tension: 0.28,
        pointRadius: 2.5,
        pointHoverRadius: 5,
      }],
    },
    options: chartOptions(),
  });
}

function renderConditionCharts() {
  const conditions = visualizationData.charts.admissions_by_condition;
  const conditionCanvas = document.getElementById("condition-chart");
  replaceChart("condition-chart", {
    ...barConfig(
      conditions.map((row) => row["Medical Condition"]),
      conditions.map((row) => row.admissions),
      "Admissions",
      { horizontal: true }
    ),
    options: {
      ...chartOptions({ horizontal: true }),
      onClick: (_event, elements) => {
        if (elements.length) {
          const row = conditions[elements[0].index];
          document.getElementById("condition-filter").value = row["Medical Condition"];
          renderConditionDetail();
          renderConditionTestChart();
        }
      },
    },
  });
  conditionCanvas.setAttribute("aria-label", "Admission counts by condition; select a bar to filter condition detail");
}

function renderConditionTestChart() {
  const selected = document.getElementById("condition-filter").value;
  const rows = visualizationData.charts.test_results_by_condition.filter((row) =>
    selected === "all" || row["Medical Condition"] === selected
  );
  const conditions = [...new Set(rows.map((row) => row["Medical Condition"]))];
  const results = [...new Set(rows.map((row) => row["Test Results"]))];
  const datasets = results.map((result, index) => ({
    label: result,
    data: conditions.map((condition) => {
      const match = rows.find((row) =>
        row["Medical Condition"] === condition && row["Test Results"] === result
      );
      return match ? match.admissions : 0;
    }),
    backgroundColor: CHART_COLORS[index],
    borderRadius: 3,
    maxBarThickness: 24,
  }));
  replaceChart("condition-test-chart", {
    type: "bar",
    data: { labels: conditions, datasets },
    options: chartOptions({ horizontal: true, stacked: true }),
  });
}

function renderConditionDetail() {
  const selected = document.getElementById("condition-filter").value;
  const all = selected === "all";
  const rows = visualizationData.charts;
  const conditionRecord = rows.admissions_by_condition.find((row) => row["Medical Condition"] === selected);
  const billingRecord = rows.billing_by_condition.find((row) => row["Medical Condition"] === selected);
  const stayRecord = rows.length_of_stay_by_condition.find((row) => row["Medical Condition"] === selected);
  const title = all ? "All conditions" : selected;
  document.getElementById("detail-condition").textContent = title;
  document.getElementById("detail-description").textContent = all
    ? "Choose a condition to view its record counts, test-result mix, age distribution, billing, and stay summaries."
    : `${formatNumber(conditionRecord?.admissions ?? 0)} admission records · ${formatPercent(conditionRecord?.share_pct ?? 0)} of the dataset`;

  const metrics = document.getElementById("detail-metrics");
  metrics.replaceChildren();
  if (all) {
    addDetailMetric(metrics, "Conditions", formatNumber(rows.admissions_by_condition.length));
    addDetailMetric(metrics, "Records", formatNumber(visualizationData.kpis.total_admissions));
    addDetailMetric(metrics, "Abnormal result rate", formatPercent(visualizationData.kpis.abnormal_test_result_pct));
    renderMiniList("detail-tests", [{ label: "Select a condition", value: "Use the selector above" }]);
    renderMiniList("detail-ages", [{ label: "Selection required", value: "Age-band split by condition" }]);
    renderMiniList("detail-genders", [{ label: "Selection required", value: "Gender split by condition" }]);
    renderMiniList("detail-stay", [{ label: "Average stay", value: `${decimalFormat.format(visualizationData.kpis.average_length_of_stay_days)} days overall` }]);
    return;
  }

  addDetailMetric(metrics, "Admissions", formatNumber(conditionRecord.admissions));
  addDetailMetric(metrics, "Mean billed amount", formatAmount(billingRecord?.mean_billing_amount));
  addDetailMetric(metrics, "Mean stay", `${decimalFormat.format(stayRecord?.mean_stay_days ?? 0)} days`);

  const testRows = rows.test_results_by_condition
    .filter((row) => row["Medical Condition"] === selected)
    .map((row) => ({ label: row["Test Results"], value: `${formatNumber(row.admissions)} · ${formatPercent(row.condition_share_pct)}` }));
  const ageRows = rows.age_group_by_condition
    .filter((row) => row["Medical Condition"] === selected)
    .map((row) => ({ label: row["Age Group"], value: `${formatNumber(row.admissions)} · ${formatPercent(row.group_share_pct)}` }));
  const genderRows = rows.gender_by_condition
    .filter((row) => row["Medical Condition"] === selected)
    .map((row) => ({ label: row.Gender, value: `${formatNumber(row.admissions)} · ${formatPercent(row.group_share_pct)}` }));
  renderMiniList("detail-tests", testRows);
  renderMiniList("detail-ages", ageRows);
  renderMiniList("detail-genders", genderRows);
  renderMiniList("detail-stay", [
    { label: "Median stay", value: `${decimalFormat.format(stayRecord.median_stay_days)} days` },
    { label: "Range", value: `${stayRecord.minimum_stay_days}–${stayRecord.maximum_stay_days} days` },
  ]);
}

function addDetailMetric(container, label, value) {
  const wrapper = textElement("div", "detail-metric", "");
  wrapper.append(textElement("span", "", label));
  wrapper.append(textElement("strong", "", value));
  container.append(wrapper);
}

function renderMiniList(id, rows) {
  const list = document.getElementById(id);
  list.replaceChildren();
  for (const row of rows) {
    const line = textElement("div", "mini-row", "");
    line.append(textElement("span", "", row.label));
    line.append(textElement("strong", "", row.value));
    list.append(line);
  }
}

function setConnectionStatus(state, label) {
  const status = document.getElementById("connection-status");
  status.dataset.state = state;
  document.getElementById("connection-label").textContent = label;
}

function populateFilters() {
  const yearSelect = document.getElementById("year-filter");
  const years = visualizationData.charts.admissions_by_year;
  for (const row of years) {
    const option = document.createElement("option");
    option.value = row["Admission Year"];
    option.textContent = row["Admission Year"];
    yearSelect.append(option);
  }
  yearSelect.disabled = false;

  const conditionSelect = document.getElementById("condition-filter");
  for (const row of visualizationData.charts.admissions_by_condition) {
    const option = document.createElement("option");
    option.value = row["Medical Condition"];
    option.textContent = row["Medical Condition"];
    conditionSelect.append(option);
  }
  conditionSelect.disabled = false;
}

function renderAllCharts() {
  const rows = visualizationData.charts;
  renderTrend();
  renderConditionCharts();
  replaceChart("age-chart", doughnutConfig(
    rows.admissions_by_age_group.map((row) => row.label),
    rows.admissions_by_age_group.map((row) => row.count)
  ));
  replaceChart("gender-chart", doughnutConfig(
    rows.admissions_by_gender.map((row) => row.label),
    rows.admissions_by_gender.map((row) => row.count)
  ));
  replaceChart("test-chart", doughnutConfig(
    rows.admissions_by_test_result.map((row) => row.label),
    rows.admissions_by_test_result.map((row) => row.count)
  ));
  replaceChart("admission-type-chart", doughnutConfig(
    rows.admissions_by_type.map((row) => row.label),
    rows.admissions_by_type.map((row) => row.count)
  ));
  replaceChart("billing-chart", barConfig(
    rows.billing_by_condition.map((row) => row["Medical Condition"]),
    rows.billing_by_condition.map((row) => row.mean_billing_amount),
    "Mean billed amount",
    { horizontal: true }
  ));
  replaceChart("payer-chart", barConfig(
    rows.billing_by_insurance.map((row) => row["Insurance Provider"]),
    rows.billing_by_insurance.map((row) => row.mean_billing_amount),
    "Mean billed amount",
    { horizontal: true }
  ));
  replaceChart("stay-chart", barConfig(
    rows.length_of_stay_by_admission_type.map((row) => row["Admission Type"]),
    rows.length_of_stay_by_admission_type.map((row) => row.mean_stay_days),
    "Mean length of stay (days)"
  ));
  renderConditionTestChart();
}

async function loadDashboard() {
  const [visualizationResponse, analysisResponse] = await Promise.all([
    fetch(`${DATA_PATH}visualization_data.json`, { cache: "no-store" }),
    fetch(`${DATA_PATH}business_analysis.json`, { cache: "no-store" }),
  ]);
  if (!visualizationResponse.ok || !analysisResponse.ok) {
    throw new Error("Backend exports are unavailable. Run `python -m backend.run_analysis` from the project root, then reload.");
  }
  [visualizationData, businessData] = await Promise.all([
    visualizationResponse.json(),
    analysisResponse.json(),
  ]);
  if (!visualizationData.kpis || !visualizationData.charts || !businessData.business_question_answers) {
    throw new Error("Backend JSON does not match the dashboard data contract. Re-run the backend analysis.");
  }

  populateFilters();
  renderKpis(visualizationData.kpis);
  renderInsights();
  renderAllCharts();
  renderConditionDetail();

  const status = document.getElementById("load-status");
  status.textContent = `Analysis loaded · ${formatNumber(visualizationData.kpis.total_admissions)} admissions · ${visualizationData.kpis.billing_amount_missing_records} billing values missing`;
  setConnectionStatus("connected", "DATA CONNECTED");
}

function setupInteractions() {
  document.getElementById("year-filter").addEventListener("change", renderTrend);
  document.getElementById("condition-filter").addEventListener("change", () => {
    renderConditionDetail();
    renderConditionTestChart();
  });
  document.getElementById("theme-toggle").addEventListener("click", () => {
    const root = document.documentElement;
    const dark = root.dataset.theme === "dark";
    root.dataset.theme = dark ? "light" : "dark";
    document.getElementById("theme-toggle").setAttribute(
      "aria-label",
      dark ? "Switch to dark theme" : "Switch to light theme"
    );
    if (visualizationData) renderAllCharts();
  });
  const menuToggle = document.getElementById("menu-toggle");
  menuToggle.addEventListener("click", () => {
    const isOpen = document.getElementById("sidebar").classList.toggle("open");
    menuToggle.setAttribute("aria-expanded", String(isOpen));
    menuToggle.setAttribute("aria-label", isOpen ? "Close navigation" : "Open navigation");
  });
  document.querySelectorAll(".side-nav a").forEach((link) => {
    link.addEventListener("click", () => {
      document.querySelectorAll(".side-nav a").forEach((item) => item.classList.remove("active"));
      link.classList.add("active");
      document.getElementById("sidebar").classList.remove("open");
      menuToggle.setAttribute("aria-expanded", "false");
    });
  });
}

setupInteractions();
loadDashboard().catch((error) => {
  const banner = document.getElementById("load-error");
  banner.hidden = false;
  banner.textContent = error.message;
  document.getElementById("load-status").textContent = "Analysis could not be loaded.";
  setConnectionStatus("error", "DATA UNAVAILABLE");
});
