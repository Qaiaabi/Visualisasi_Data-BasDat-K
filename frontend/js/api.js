
const API_BASE_URL = "http://127.0.0.1:8000/api";

async function fetchAPI(endpoint) {
    const response = await fetch(`${API_BASE_URL}${endpoint}`);

    if (!response.ok) {
        throw new Error(`API Error: HTTP ${response.status}`);
    }

    return await response.json();
}

async function getDashboardSummary() {
    return fetchAPI("/dashboard/summary");
}

async function getLabelDistribution() {
    return fetchAPI("/dashboard/labels");
}

async function getSourceDistribution() {
    return fetchAPI("/dashboard/sources");
}

