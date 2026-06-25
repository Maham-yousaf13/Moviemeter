/**
 * Loading Skeletons
 */
function showSkeletons(containerId, count = 10) {
    const container = document.getElementById(containerId);
    if (!container) return;
    
    let html = '';
    for (let i = 0; i < count; i++) {
        html += `
            <div class="skeleton-card fade-in fade-in-delay-${(i % 5) + 1}">
                <div class="skeleton-poster skeleton"></div>
                <div class="skeleton-body">
                    <div class="skeleton-title skeleton"></div>
                    <div class="skeleton-text skeleton"></div>
                    <div class="skeleton-rating skeleton"></div>
                </div>
            </div>
        `;
    }
    container.innerHTML = html;
}

function hideSkeletons(containerId) {
    const container = document.getElementById(containerId);
    if (!container) return;
    container.innerHTML = '';
}

function showChartSkeletons() {
    document.querySelectorAll('.chart-wrapper').forEach(function(el) {
        el.innerHTML = `
            <div class="skeleton-chart skeleton" style="height: 300px; width: 100%; border-radius: 12px;"></div>
        `;
    });
}

function hideChartSkeletons() {
    document.querySelectorAll('.chart-wrapper').forEach(function(el) {
        el.innerHTML = '';
    });
}