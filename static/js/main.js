function switchTab(tab) {
    document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
    document.querySelectorAll('.tab-content').forEach(c => c.classList.remove('active'));
    document.getElementById('tab-' + tab).classList.add('active');
    document.getElementById('content-' + tab).classList.add('active');
}

function showLoading() {
    const overlay = document.getElementById('loading-overlay');
    if (overlay) overlay.classList.remove('hidden');
}

// Strip @ from username input
const usernameInput = document.getElementById('username-input');
if (usernameInput) {
    usernameInput.addEventListener('input', function() {
        if (this.value.startsWith('@')) {
            this.value = this.value.slice(1);
        }
    });
}

// Chart.js initialization for result page
if (typeof Chart !== 'undefined' && typeof followers !== 'undefined') {
    Chart.defaults.color = '#a0a0b0';
    Chart.defaults.borderColor = 'rgba(255,255,255,0.08)';

    // Doughnut chart - Account Metrics Distribution
    const metricsCtx = document.getElementById('metricsChart');
    if (metricsCtx) {
        new Chart(metricsCtx, {
            type: 'doughnut',
            data: {
                labels: ['Followers', 'Following', 'Posts'],
                datasets: [{
                    data: [followers || 1, following || 1, posts || 1],
                    backgroundColor: [
                        'rgba(131, 58, 180, 0.8)',
                        'rgba(253, 29, 29, 0.8)',
                        'rgba(252, 176, 69, 0.8)'
                    ],
                    borderColor: [
                        'rgba(131, 58, 180, 1)',
                        'rgba(253, 29, 29, 1)',
                        'rgba(252, 176, 69, 1)'
                    ],
                    borderWidth: 2
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        position: 'bottom',
                        labels: { padding: 15, font: { size: 12 } }
                    }
                },
                cutout: '65%'
            }
        });
    }

    // Bar chart - Trust Analysis
    const trustCtx = document.getElementById('trustChart');
    if (trustCtx) {
        new Chart(trustCtx, {
            type: 'bar',
            data: {
                labels: ['Trust Score', 'Fake Probability'],
                datasets: [{
                    label: 'Percentage',
                    data: [trustScore, fakeProb],
                    backgroundColor: [
                        'rgba(0, 212, 170, 0.7)',
                        'rgba(255, 71, 87, 0.7)'
                    ],
                    borderColor: [
                        'rgba(0, 212, 170, 1)',
                        'rgba(255, 71, 87, 1)'
                    ],
                    borderWidth: 2,
                    borderRadius: 8
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                scales: {
                    y: {
                        beginAtZero: true,
                        max: 100,
                        ticks: { callback: v => v + '%' },
                        grid: { color: 'rgba(255,255,255,0.05)' }
                    },
                    x: { grid: { display: false } }
                },
                plugins: {
                    legend: { display: false },
                    tooltip: {
                        callbacks: {
                            label: ctx => ctx.raw.toFixed(1) + '%'
                        }
                    }
                }
            }
        });
    }
}
