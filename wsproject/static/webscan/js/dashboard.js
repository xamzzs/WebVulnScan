/**
 * Dashboard JavaScript
 * Handles Chart.js initialization and interactivity
 */

let activityChart = null;

/**
 * Initialize dashboard chart with data
 * @param {Object} data - Chart data with labels, scansPerformed, issuesFound
 */
function initDashboardChart(data) {
    const ctx = document.getElementById('activityChart');
    
    if (!ctx) {
        console.warn('Chart element not found');
        return;
    }

    if (activityChart) {
        activityChart.destroy();
    }

    activityChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: data.labels,
            datasets: [
                {
                    label: 'Scans Performed',
                    data: data.scansPerformed,
                    borderColor: '#00FF66',
                    backgroundColor: 'rgba(0, 255, 102, 0.1)',
                    borderWidth: 2,
                    tension: 0.4,
                    fill: true,
                    pointBackgroundColor: '#00FF66',
                    pointBorderColor: '#00FF66',
                    pointRadius: 5,
                    pointHoverRadius: 7,
                    pointShadowBlur: 10,
                },
                {
                    label: 'Issues Found',
                    data: data.issuesFound,
                    borderColor: '#FF4D4D',
                    backgroundColor: 'transparent',
                    borderWidth: 2,
                    tension: 0.4,
                    borderDash: [5, 5],
                    pointBackgroundColor: '#FF4D4D',
                    pointBorderColor: '#FF4D4D',
                    pointRadius: 5,
                    pointHoverRadius: 7,
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            plugins: {
                legend: {
                    labels: {
                        color: '#7E8A97',
                        font: {
                            family: 'Inter, sans-serif',
                            size: 12,
                        },
                        padding: 15,
                        usePointStyle: true,
                        boxWidth: 8,
                    }
                },
                tooltip: {
                    backgroundColor: 'rgba(10, 17, 23, 0.9)',
                    titleColor: '#00FF66',
                    bodyColor: '#F2F5F7',
                    borderColor: '#123126',
                    borderWidth: 1,
                    padding: 12,
                    displayColors: true,
                    callbacks: {
                        label: function (context) {
                            return context.dataset.label + ': ' + context.parsed.y;
                        }
                    }
                },
                filler: {
                    propagate: true
                }
            },
            scales: {
                y: {
                    grid: {
                        color: '#123126',
                        drawBorder: false,
                    },
                    ticks: {
                        color: '#7E8A97',
                        font: {
                            family: 'Inter, sans-serif',
                        }
                    },
                    beginAtZero: true,
                },
                x: {
                    grid: {
                        display: false,
                        drawBorder: false,
                    },
                    ticks: {
                        color: '#7E8A97',
                        font: {
                            family: 'Inter, sans-serif',
                        }
                    }
                }
            },
            // Smooth animation
            animation: {
                duration: 750,
                easing: 'easeInOutQuart',
            }
        }
    });
}

/**
 * Sidebar navigation - Future implementation for SPA routing
 * Currently just toggles active state
 */
document.querySelectorAll('.nav-link[data-target]').forEach(link => {
    link.addEventListener('click', function (e) {
        // Don't prevent default for now - let Django handle routing
        const target = this.getAttribute('data-target');
        
        // Update active state
        document.querySelectorAll('.nav-link').forEach(el => {
            el.classList.remove('active');
        });
        this.classList.add('active');
    });
});

/**
 * Auto-refresh dashboard data periodically
 * Uncomment to enable (useful for live running scans)
 */
/*
function refreshDashboard() {
    fetch(window.location.href)
        .then(response => response.text())
        .then(html => {
            // Parse and update only changed elements
            const parser = new DOMParser();
            const newDoc = parser.parseFromString(html, 'text/html');
            
            // Update stat cards
            const oldCards = document.querySelectorAll('.card .fs-4');
            const newCards = newDoc.querySelectorAll('.card .fs-4');
            
            oldCards.forEach((card, index) => {
                if (newCards[index] && card.textContent !== newCards[index].textContent) {
                    card.textContent = newCards[index].textContent;
                }
            });
        })
        .catch(err => console.error('Dashboard refresh failed:', err));
}

// Refresh every 30 seconds
setInterval(refreshDashboard, 30000);
*/

// Initialize chart on page load
document.addEventListener('DOMContentLoaded', function () {
    console.log('Dashboard initialized');
    // Chart will be initialized by inline script in template
});
