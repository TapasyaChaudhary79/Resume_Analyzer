const canvas = document.getElementById('skillsChart');
if (canvas) {
    const ctx = canvas.getContext('2d');
    const rawData = canvas.dataset.missing || '[]';
    const missingData = JSON.parse(rawData);

    const skillsData = {
        labels: missingData.map(item => item[0] || ''),
        datasets: [{
            label: 'Missing Count',
            data: missingData.map(item => item[1] || 0),
            backgroundColor: [
                'rgba(255, 99, 132, 0.6)',
                'rgba(54, 162, 235, 0.6)',
                'rgba(255, 206, 86, 0.6)',
                'rgba(75, 192, 192, 0.6)',
                'rgba(153, 102, 255, 0.6)',
                'rgba(255, 159, 64, 0.6)'
            ],
            borderColor: 'rgba(0, 0, 0, 0.8)',
            borderWidth: 1
        }]
    };

    const config = {
        type: 'bar',
        data: skillsData,
        options: {
            responsive: true,
            maintainAspectRatio: false,
            indexAxis: 'y',
            plugins: {
                legend: { display: false },
                title: {
                    display: true,
                    text: 'Missing Skills For This Account',
                    font: { size: 18 }
                }
            },
            scales: {
                x: {
                    beginAtZero: true,
                    ticks: { color: '#333', font: { weight: 'bold' }, precision: 0 }
                },
                y: {
                    ticks: { color: '#333', autoSkip: false }
                }
            }
        }
    };

    new Chart(ctx, config);
}
