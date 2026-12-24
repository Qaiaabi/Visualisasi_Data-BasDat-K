
let trafficDonutChart = null;
let labelsBarChart = null;
let sourcesBarChart = null;

Chart.defaults.color = "#8291a8";
Chart.defaults.font.family = "DM Sans, sans-serif";

const gridColor = "rgba(130, 145, 168, 0.12)";

function renderTrafficDonut(summary) {
    const canvas = document.getElementById("trafficDonut");
    const ctx = canvas.getContext("2d");

    if (trafficDonutChart) trafficDonutChart.destroy();

    trafficDonutChart = new Chart(ctx, {
        type: "doughnut",
        data: {
            labels: ["BENIGN", "ATTACK"],
            datasets: [{
                data: [summary.benign, summary.attack],
                backgroundColor: ["#34d399", "#fb7185"],
                borderColor: "#101a2b",
                borderWidth: 5,
                hoverOffset: 7
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            cutout: "76%",
            plugins: {
                legend: { display: false },
                tooltip: {
                    callbacks: {
                        label: (context) =>
                            `${context.label}: ${context.parsed.toLocaleString("en-US")}`
                    }
                }
            }
        }
    });

    const total = summary.total_traffic || 1;
    const benignPercent = (summary.benign / total * 100).toFixed(1);
    const attackPercent = (summary.attack / total * 100).toFixed(1);

    document.getElementById("traffic-legend").innerHTML = `
        <div class="legend-item">
            <span class="legend-color" style="background:#34d399"></span>
            <div>BENIGN <strong>${benignPercent}%</strong></div>
        </div>
        <div class="legend-item">
            <span class="legend-color" style="background:#fb7185"></span>
            <div>ATTACK <strong>${attackPercent}%</strong></div>
        </div>
    `;
}

function renderLabelsChart(items) {
    const canvas = document.getElementById("labelsChart");

    if (labelsBarChart) labelsBarChart.destroy();

    labelsBarChart = new Chart(canvas, {
        type: "bar",
        data: {
            labels: items.map(item => item.label),
            datasets: [{
                label: "Traffic",
                data: items.map(item => item.total_traffic),
                backgroundColor: items.map(item =>
                    item.label === "BENIGN" ? "#34d399" : "#22d3ee"
                ),
                borderRadius: 5,
                maxBarThickness: 25
            }]
        },
        options: {
            indexAxis: "y",
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false },
                tooltip: {
                    callbacks: {
                        label: context =>
                            ` ${context.parsed.x.toLocaleString("en-US")} flows`
                    }
                }
            },
            scales: {
                x: {
                    beginAtZero: true,
                    grid: { color: gridColor },
                    ticks: {
                        callback: value => Number(value).toLocaleString("en-US")
                    }
                },
                y: {
                    grid: { display: false },
                    ticks: {
                        font: { size: 10 }
                    }
                }
            }
        }
    });
}

function renderSourcesChart(items) {
    const canvas = document.getElementById("sourcesChart");

    if (sourcesBarChart) sourcesBarChart.destroy();

    sourcesBarChart = new Chart(canvas, {
        type: "bar",
        data: {
            labels: items.map(item =>
                item.source_file.replace(".pcap_ISCX.csv", "")
            ),
            datasets: [{
                label: "Traffic",
                data: items.map(item => item.total_traffic),
                backgroundColor: "#3b82f6",
                hoverBackgroundColor: "#22d3ee",
                borderRadius: 5,
                maxBarThickness: 38
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false },
                tooltip: {
                    callbacks: {
                        label: context =>
                            ` ${context.parsed.y.toLocaleString("en-US")} flows`
                    }
                }
            },
            scales: {
                x: {
                    grid: { display: false },
                    ticks: {
                        maxRotation: 35,
                        minRotation: 15,
                        font: { size: 9 }
                    }
                },
                y: {
                    beginAtZero: true,
                    grid: { color: gridColor },
                    ticks: {
                        callback: value => Number(value).toLocaleString("en-US")
                    }
                }
            }
        }
    });
}
