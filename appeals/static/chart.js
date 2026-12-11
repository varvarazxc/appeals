document.addEventListener("DOMContentLoaded", function() {
    const chartDataDiv = document.getElementById('chart-data');
    
    if (!chartDataDiv) return;

    const labels = JSON.parse(chartDataDiv.getAttribute('data-labels'));
    const dataValues = JSON.parse(chartDataDiv.getAttribute('data-values'));

    const ctx = document.getElementById('statsChart').getContext('2d');

    new Chart(ctx, {
        type: 'doughnut', 
        data: {
            labels: labels,
            datasets: [{
                data: dataValues,
                backgroundColor: ['#2e7d32', '#1565c0', '#c62828'],
                borderWidth: 1
            }]
        },
        options: {
            responsive: true,
            plugins: {
                legend: { position: 'bottom' }
            }
        }
    });
});