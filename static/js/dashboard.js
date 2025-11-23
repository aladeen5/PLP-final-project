// Dashboard interactivity and charts

let performanceChart, allocationChart;

// Initialize when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    initializeCharts();
    initializeModal();
    initializeEventListeners();
    loadPortfolioData();
});

// Initialize charts
function initializeCharts() {
    // Performance Chart
    const perfCtx = document.getElementById('performanceChart');
    if (perfCtx) {
        performanceChart = new Chart(perfCtx, {
            type: 'line',
            data: {
                labels: [],
                datasets: [{
                    label: 'Portfolio Value',
                    data: [],
                    borderColor: '#6366f1',
                    backgroundColor: 'rgba(99, 102, 241, 0.1)',
                    borderWidth: 2,
                    fill: true,
                    tension: 0.4
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        display: false
                    },
                    tooltip: {
                        mode: 'index',
                        intersect: false,
                        callbacks: {
                            label: function(context) {
                                return '$' + context.parsed.y.toLocaleString('en-US', {
                                    minimumFractionDigits: 2,
                                    maximumFractionDigits: 2
                                });
                            }
                        }
                    }
                },
                scales: {
                    y: {
                        beginAtZero: false,
                        ticks: {
                            callback: function(value) {
                                return '$' + value.toLocaleString();
                            }
                        }
                    }
                }
            }
        });
    }

    // Allocation Pie Chart
    const allocCtx = document.getElementById('allocationChart');
    if (allocCtx) {
        allocationChart = new Chart(allocCtx, {
            type: 'doughnut',
            data: {
                labels: ['US Stocks', 'Bonds', 'International', 'REITs', 'Cash'],
                datasets: [{
                    data: [40, 25, 15, 10, 10],
                    backgroundColor: [
                        '#6366f1',
                        '#10b981',
                        '#f59e0b',
                        '#ef4444',
                        '#8b5cf6'
                    ],
                    borderWidth: 0
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        display: false
                    },
                    tooltip: {
                        callbacks: {
                            label: function(context) {
                                return context.label + ': ' + context.parsed + '%';
                            }
                        }
                    }
                }
            }
        });
    }
}

// Load portfolio data
async function loadPortfolioData(period = '1M') {
    try {
        const response = await fetch(`/portfolio/api/performance/?period=${period}`);
        const data = await response.json();

        if (performanceChart && data.labels && data.values) {
            performanceChart.data.labels = data.labels;
            performanceChart.data.datasets[0].data = data.values;
            performanceChart.update();
        }
    } catch (error) {
        console.error('Error loading portfolio data:', error);
        showNotification('Error loading portfolio data', 'error');
    }
}

// Modal functionality
function initializeModal() {
    const modal = document.getElementById('recommendationModal');
    const btn = document.getElementById('getRecommendationBtn');
    const closeBtn = modal?.querySelector('.modal-close');
    const cancelBtn = document.getElementById('cancelBtn');

    if (btn && modal) {
        btn.onclick = function() {
            modal.style.display = 'flex';
            generateRecommendation();
        };
    }

    if (closeBtn) {
        closeBtn.onclick = function() {
            modal.style.display = 'none';
        };
    }

    if (cancelBtn) {
        cancelBtn.onclick = function() {
            modal.style.display = 'none';
        };
    }

    window.onclick = function(event) {
        if (event.target === modal) {
            modal.style.display = 'none';
        }
    };
}

// Generate AI recommendation
async function generateRecommendation() {
    const loadingState = document.getElementById('loadingState');
    const resultDiv = document.getElementById('recommendationResult');

    if (loadingState) loadingState.style.display = 'block';
    if (resultDiv) resultDiv.style.display = 'none';

    try {
        const response = await fetch('/portfolio/api/get-recommendation/', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': getCookie('csrftoken')
            }
        });

        const data = await response.json();

        if (data.success) {
            displayRecommendation(data.recommendation);
        } else {
            showNotification('Error generating recommendation: ' + data.error, 'error');
        }
    } catch (error) {
        console.error('Error:', error);
        showNotification('Failed to generate recommendation', 'error');
    } finally {
        if (loadingState) loadingState.style.display = 'none';
    }
}

// Display recommendation results
function displayRecommendation(recommendation) {
    const resultDiv = document.getElementById('recommendationResult');
    if (!resultDiv) return;

    const { allocation, metrics } = recommendation;

    let html = '<div class="recommendation-details">';

    // Metrics
    html += '<div class="metrics-grid">';
    html += `
        <div class="metric-item">
            <div class="metric-label">Expected Return</div>
            <div class="metric-value">${(metrics.expected_return * 100).toFixed(2)}%</div>
        </div>
        <div class="metric-item">
            <div class="metric-label">Volatility</div>
            <div class="metric-value">${(metrics.expected_volatility * 100).toFixed(2)}%</div>
        </div>
        <div class="metric-item">
            <div class="metric-label">Sharpe Ratio</div>
            <div class="metric-value">${metrics.sharpe_ratio.toFixed(2)}</div>
        </div>
    `;
    html += '</div>';

    // Allocation breakdown
    html += '<div class="allocation-breakdown">';
    html += '<h4>Recommended Allocation:</h4>';
    html += '<div class="allocation-bars">';

    for (const [asset, percentage] of Object.entries(allocation)) {
        const percent = (percentage * 100).toFixed(1);
        html += `
            <div class="allocation-bar-item">
                <div class="bar-label">${asset}</div>
                <div class="bar-container">
                    <div class="bar-fill" style="width: ${percent}%"></div>
                </div>
                <div class="bar-percentage">${percent}%</div>
            </div>
        `;
    }

    html += '</div></div></div>';

    resultDiv.innerHTML = html;
    resultDiv.style.display = 'block';
    resultDiv.dataset.recommendationId = recommendation.id;
}

// Apply recommendation
const applyBtn = document.getElementById('applyRecommendationBtn');
if (applyBtn) {
    applyBtn.addEventListener('click', async function() {
        const resultDiv = document.getElementById('recommendationResult');
        const recommendationId = resultDiv?.dataset.recommendationId;

        if (!recommendationId) return;

        try {
            const response = await fetch(`/portfolio/api/apply-recommendation/${recommendationId}/`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': getCookie('csrftoken')
                }
            });

            const data = await response.json();

            if (data.success) {
                showNotification('Recommendation applied successfully!', 'success');
                document.getElementById('recommendationModal').style.display = 'none';
                setTimeout(() => location.reload(), 1500);
            } else {
                showNotification('Error applying recommendation: ' + data.error, 'error');
            }
        } catch (error) {
            console.error('Error:', error);
            showNotification('Failed to apply recommendation', 'error');
        }
    });
}

// Event listeners
function initializeEventListeners() {
    // Chart period buttons
    document.querySelectorAll('.btn-tab').forEach(btn => {
        btn.addEventListener('click', function() {
            document.querySelectorAll('.btn-tab').forEach(b => b.classList.remove('active'));
            this.classList.add('active');
            loadPortfolioData(this.textContent);
        });
    });

    // Sidebar navigation
    document.querySelectorAll('.nav-item').forEach(item => {
        item.addEventListener('click', function() {
            document.querySelectorAll('.nav-item').forEach(i => i.classList.remove('active'));
            this.classList.add('active');
        });
    });
}

// Utility function
function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}

function showNotification(message, type) {
    if (window.dashboardUtils && window.dashboardUtils.showNotification) {
        window.dashboardUtils.showNotification(message, type);
    } else {
        alert(message);
    }
}

// Export functions
window.dashboardFunctions = {
    loadPortfolioData,
    generateRecommendation,
    displayRecommendation
};

