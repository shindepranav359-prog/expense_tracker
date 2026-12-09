/**
 * SmartTrack Client-side Interactions (Light-only theme)
 */

document.addEventListener('DOMContentLoaded', function() {
    // 1. Initialize Bootstrap Toast auto-dismiss
    initToasts();

    // 2. Setup Loading Spinner on POST form submissions
    initLoadingSpinner();

    // 3. Initialize Dashboard Charts (if canvas elements are present)
    if (document.getElementById('historyChart') ||
        document.getElementById('expenseCategoryPieChart') ||
        document.getElementById('budgetDoughnutChart')) {
        fetchAndRenderCharts();
    }
});

/* ==========================================================================
   TOAST NOTIFICATIONS
   ========================================================================== */

function initToasts() {
    const toastElList = [].slice.call(document.querySelectorAll('.toast'));
    toastElList.map(function(toastEl) {
        const toast = new bootstrap.Toast(toastEl, { delay: 5000 });
        toast.show();
    });
}

/* ==========================================================================
   FORM SUBMISSION SPINNER
   ========================================================================== */

function initLoadingSpinner() {
    const forms = document.querySelectorAll('form');
    const spinner = document.getElementById('loading-spinner');

    forms.forEach(form => {
        if (form.method.toLowerCase() === 'post') {
            form.addEventListener('submit', function() {
                if (form.checkValidity()) {
                    spinner.classList.remove('d-none');
                }
            });
        }
    });
}

/* ==========================================================================
   DYNAMIC CHART.JS VISUALIZATIONS
   ========================================================================== */

function fetchAndRenderCharts() {
    fetch('/dashboard/data')
        .then(response => response.json())
        .then(data => {
            renderPieChart(data.expense_by_category);
            renderDoughnutChart(data.budget_usage);
            renderHistoryChart(data.monthly_history);
        })
        .catch(err => console.error('Error fetching dashboard chart data:', err));
}

function renderPieChart(categoryData) {
    const ctx = document.getElementById('expenseCategoryPieChart');
    if (!ctx) return;

    const labels = Object.keys(categoryData);
    const data = Object.values(categoryData);

    if (labels.length === 0) {
        labels.push('No Expenses');
        data.push(1);
    }

    const chartColors = [
        '#f43f5e', '#44be08', '#10b981', '#f59e0b',
        '#0ea5e9', '#a855f7', '#fb923c', '#2dd4bf', '#64748b'
    ];

    const colors = labels[0] === 'No Expenses' ? ['#e2e8f0'] : chartColors.slice(0, labels.length);

    new Chart(ctx, {
        type: 'pie',
        data: {
            labels: labels,
            datasets: [{
                data: data,
                backgroundColor: colors,
                borderWidth: 1,
                borderColor: '#ffffff'
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: 'bottom',
                    labels: {
                        color: '#5a7a5a',
                        font: { family: 'Inter', size: 11 }
                    }
                }
            }
        }
    });
}

function renderDoughnutChart(budgetData) {
    const ctx = document.getElementById('budgetDoughnutChart');
    if (!ctx) return;

    let data, labels, colors;

    if (budgetData.budget === 0) {
        labels = ['No Budget Set'];
        data = [1];
        colors = ['#f1f5f9'];
    } else if (budgetData.spent > budgetData.budget) {
        labels = ['Exceeded Limit'];
        data = [budgetData.spent];
        colors = ['#f43f5e'];
    } else {
        labels = ['Spent', 'Remaining'];
        data = [budgetData.spent, budgetData.remaining];
        colors = ['#44be08', '#d4e8d0'];
    }

    new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: labels,
            datasets: [{
                data: data,
                backgroundColor: colors,
                borderWidth: 1,
                borderColor: '#ffffff'
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            cutout: '70%',
            plugins: {
                legend: {
                    position: 'bottom',
                    labels: {
                        color: '#5a7a5a',
                        font: { family: 'Inter', size: 11 }
                    }
                }
            }
        }
    });
}

function renderHistoryChart(historyData) {
    const ctx = document.getElementById('historyChart');
    if (!ctx) return;

    const labels = historyData.map(h => h.month);
    const incomes = historyData.map(h => h.income);
    const expenses = historyData.map(h => h.expense);

    new Chart(ctx, {
        type: 'bar',
        data: {
            labels: labels,
            datasets: [
                {
                    type: 'line',
                    label: 'Income',
                    data: incomes,
                    borderColor: '#44be08',
                    borderWidth: 3,
                    fill: false,
                    tension: 0.4,
                    pointBackgroundColor: '#44be08'
                },
                {
                    type: 'bar',
                    label: 'Expenses',
                    data: expenses,
                    backgroundColor: 'rgba(239, 68, 68, 0.7)',
                    hoverBackgroundColor: '#ef4444',
                    borderRadius: 4
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: 'top',
                    labels: {
                        color: '#5a7a5a',
                        font: { family: 'Inter', size: 11 }
                    }
                }
            },
            scales: {
                x: {
                    grid: { color: 'rgba(212, 232, 208, 0.7)' },
                    ticks: { color: '#5a7a5a', font: { family: 'Inter', size: 10 } }
                },
                y: {
                    grid: { color: 'rgba(212, 232, 208, 0.7)' },
                    ticks: { color: '#5a7a5a', font: { family: 'Inter', size: 10 } }
                }
            }
        }
    });
}
