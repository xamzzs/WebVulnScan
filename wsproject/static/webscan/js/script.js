// --- 1. Chart.js Initialization (Dashboard) ---
// Only initialize if the activityChart element exists (dashboard page)
document.addEventListener('DOMContentLoaded', function() {
    const chartElement = document.getElementById('activityChart');
    if (chartElement) {
        const ctx = chartElement.getContext('2d');
        new Chart(ctx, {
            type: 'line',
            data: {
                labels: ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'],
                datasets: [
                    {
                        label: 'Scans Performed',
                        data: [4, 7, 5, 12, 8, 3, 6],
                        borderColor: '#00FF66',
                        backgroundColor: 'rgba(0, 255, 102, 0.1)',
                        borderWidth: 2,
                        tension: 0.4,
                        fill: true
                    },
                    {
                        label: 'Issues Found',
                        data: [2, 5, 1, 8, 3, 0, 2],
                        borderColor: '#FF4D4D',
                        backgroundColor: 'transparent',
                        borderWidth: 2,
                        tension: 0.4,
                        borderDash: [5, 5]
                    }
                ]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { labels: { color: '#7E8A97', font: { family: 'Inter' } } }
                },
                scales: {
                    y: {
                        grid: { color: '#123126' },
                        ticks: { color: '#7E8A97' }
                    },
                    x: {
                        grid: { display: false },
                        ticks: { color: '#7E8A97' }
                    }
                }
            }
        });
    }

    // --- 2. Scan Simulation (New Scan Page) ---
    const startScanButton = document.getElementById('btnStartScan');
    if (startScanButton) {
        startScanButton.addEventListener('click', function() {
            startSimulation();
        });
    }

    // --- 3. CSV Export Function ---
    const csvButton = document.getElementById('btn-export-csv');
    if (csvButton) {
        csvButton.addEventListener('click', function(e) {
            e.preventDefault();
            exportToCSV();
        });
    }

    // --- 4. PDF Export Function ---
    const pdfButton = document.getElementById('btn-export-pdf');
    if (pdfButton) {
        pdfButton.addEventListener('click', function(e) {
            e.preventDefault();
            exportToPDF();
        });
    }
});

// Scan simulation function
function startSimulation() {
    const urlInput = document.getElementById('targetUrl').value;
    if(!urlInput) {
        alert("Please enter a target URL.");
        return;
    }

    // Disable inputs
    document.getElementById('btnStartScan').disabled = true;
    document.getElementById('btnReset').disabled = true;
    document.getElementById('targetUrl').disabled = true;
    
    // Show progress area
    const progressArea = document.getElementById('scanProgressArea');
    progressArea.classList.remove('d-none');
    
    const bar = document.getElementById('scanProgressBar');
    const pct = document.getElementById('scanPercent');
    const log = document.getElementById('scanLog');
    
    let progress = 0;
    const interval = setInterval(() => {
        progress += Math.floor(Math.random() * 15) + 5;
        if(progress >= 100) {
            progress = 100;
            clearInterval(interval);
            setTimeout(() => {
                // Redirect to results page
                window.location.href = '/scan/results/';
            }, 1000);
        }
        
        bar.style.width = progress + '%';
        pct.innerText = progress + '%';
        
        if(progress > 20 && progress < 50) log.innerHTML += '<span class="text-muted">[*] Resolving target host...</span><br>';
        if(progress > 50 && progress < 80) log.innerHTML += '<span class="text-primary">[*] Injecting payloads (SQLi)...</span><br>';
        if(progress > 80 && progress < 100) log.innerHTML += '<span class="text-warning">[*] Analyzing responses...</span><br>';
        
    }, 600);
}

// CSV Export Function
function exportToCSV() {
    // Get the findings table
    const table = document.querySelector('.table');
    if (!table) {
        alert('No findings table found to export.');
        return;
    }

    // Extract headers
    const headers = [];
    table.querySelectorAll('thead th').forEach(th => {
        headers.push('"' + th.textContent.trim().replace(/"/g, '""') + '"');
    });
    const csvContent = [headers.join(',')];

    // Extract rows
    table.querySelectorAll('tbody tr').forEach(tr => {
        const row = [];
        tr.querySelectorAll('td').forEach(td => {
            const text = td.textContent.trim().replace(/"/g, '""');
            row.push('"' + text + '"');
        });
        csvContent.push(row.join(','));
    });

    // Create blob and download
    const csv = csvContent.join('\n');
    const blob = new Blob([csv], { type: 'text/csv;charset=utf-8;' });
    const link = document.createElement('a');
    const url = URL.createObjectURL(blob);
    link.setAttribute('href', url);
    link.setAttribute('download', 'scan-report-SCN-1043.csv');
    link.click();
    URL.revokeObjectURL(url);
}

// PDF Export Function
function exportToPDF() {
    const element = document.querySelector('.page-content');
    if (!element) {
        alert('Page content not found.');
        return;
    }

    const opt = {
        margin: 10,
        filename: 'scan-report-SCN-1043.pdf',
        image: { type: 'jpeg', quality: 0.98 },
        html2canvas: { scale: 2, backgroundColor: '#05090D' },
        jsPDF: { 
            orientation: 'portrait', 
            unit: 'mm', 
            format: 'a4',
            compress: true
        }
    };

    html2pdf().set(opt).from(element).save();
}
