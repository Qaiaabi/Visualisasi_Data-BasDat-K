
const numberFormat = new Intl.NumberFormat("id-ID");

function formatNumber(value) {
    return numberFormat.format(value ?? 0);
}

function showToast(message) {
    const toast = document.getElementById("toast");
    toast.textContent = message;
    toast.classList.add("show");

    setTimeout(() => {
        toast.classList.remove("show");
    }, 2800);
}

function setConnectionStatus(online) {
    const apiDot = document.getElementById("api-dot");
    const apiStatus = document.getElementById("api-status");
    const sidebarStatus = document.getElementById("sidebar-status");

    apiDot.className = `status-dot ${online ? "online" : "offline"}`;
    apiStatus.textContent = online ? "API Connected" : "API Disconnected";
    sidebarStatus.textContent = online ? "Operational" : "Connection Failed";
}

async function loadDashboard() {
    const refreshButton = document.getElementById("refresh-button");

    refreshButton.classList.add("loading");
    refreshButton.disabled = true;

    try {
        const [summary, labels, sources] = await Promise.all([
            getDashboardSummary(),
            getLabelDistribution(),
            getSourceDistribution()
        ]);

        if (
            summary.status !== "success" ||
            labels.status !== "success" ||
            sources.status !== "success"
        ) {
            throw new Error("API returned an unexpected response.");
        }

        // Update statistic cards
        document.getElementById("total-traffic").textContent =
            formatNumber(summary.total_traffic);

        document.getElementById("benign-traffic").textContent =
            formatNumber(summary.benign);

        document.getElementById("attack-traffic").textContent =
            formatNumber(summary.attack);

        document.getElementById("total-labels").textContent =
            formatNumber(summary.total_labels);

        document.getElementById("donut-total").textContent =
            formatNumber(summary.total_traffic);

        // Render charts
        renderTrafficDonut(summary);
        renderLabelsChart(labels.data);
        renderSourcesChart(sources.data);

        setConnectionStatus(true);
    } catch (error) {
        console.error("Dashboard loading failed:", error);
        setConnectionStatus(false);
        showToast("Gagal mengambil data. Periksa koneksi FastAPI.");
    } finally {
        refreshButton.classList.remove("loading");
        refreshButton.disabled = false;
    }
}

document.addEventListener("DOMContentLoaded", () => {
    loadDashboard();

    document
        .getElementById("refresh-button")
        .addEventListener("click", () => {
            loadDashboard();
            showToast("Memperbarui data dashboard...");
        });

    document.querySelectorAll(".nav-link").forEach(link => {
        link.addEventListener("click", () => {
            document.querySelectorAll(".nav-link").forEach(item => {
                item.classList.remove("active");
            });

            link.classList.add("active");
        });
    });
});

