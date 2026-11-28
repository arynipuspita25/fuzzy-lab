/**
 * fuzzy_charts.js
 * Inisialisasi dan pembaruan kurva fungsi keanggotaan menggunakan Chart.js
 */

let chartHarga = null;
let chartKebersihan = null;
let chartJarak = null;
let chartOutput = null;

function initFuzzyCharts(initialData) {
    const harga = initialData?.input?.harga || 15000;
    const kebersihan = initialData?.input?.kebersihan || 8.5;
    const jarak = initialData?.input?.jarak || 2.0;
    const muHarga = initialData?.fuzzifikasi?.harga || { Murah: 0.75, Mahal: 0.25 };
    const muKebersihan = initialData?.fuzzifikasi?.kebersihan || { Kotor: 0, Bersih: 1 };
    const muJarak = initialData?.fuzzifikasi?.jarak || { Dekat: 0.75, Jauh: 0.25 };

    // 1. Kurva Harga (Domain 8.000 - 30.000)
    const ctxHarga = document.getElementById('chartHarga')?.getContext('2d');
    if (ctxHarga) {
        chartHarga = new Chart(ctxHarga, {
            type: 'line',
            data: {
                labels: [8000, 12000, 18000, 24000, 30000],
                datasets: [
                    {
                        label: 'Murah',
                        data: [
                            { x: 8000, y: 1.0 },
                            { x: 12000, y: 1.0 },
                            { x: 24000, y: 0.0 },
                            { x: 30000, y: 0.0 },
                        ],
                        borderColor: '#ea580c',
                        backgroundColor: 'rgba(234, 88, 12, 0.1)',
                        tension: 0,
                        borderWidth: 2.5,
                        fill: true,
                    },
                    {
                        label: 'Mahal',
                        data: [
                            { x: 8000, y: 0.0 },
                            { x: 12000, y: 0.0 },
                            { x: 24000, y: 1.0 },
                            { x: 30000, y: 1.0 },
                        ],
                        borderColor: '#dc2626',
                        backgroundColor: 'rgba(220, 38, 38, 0.1)',
                        tension: 0,
                        borderWidth: 2.5,
                        fill: true,
                    },
                    {
                        label: 'Input Posisi',
                        data: [
                            { x: harga, y: muHarga.Murah },
                            { x: harga, y: muHarga.Mahal },
                        ],
                        borderColor: '#2563eb',
                        backgroundColor: '#2563eb',
                        pointRadius: 6,
                        pointHoverRadius: 8,
                        showLine: false,
                        type: 'scatter',
                    }
                ]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                scales: {
                    x: { type: 'linear', min: 8000, max: 30000, title: { display: true, text: 'Harga (Rp)' } },
                    y: { min: 0, max: 1.05, title: { display: true, text: 'Derajat Keanggotaan (μ)' } }
                }
            }
        });
    }

    // 2. Kurva Kebersihan (Domain 0 - 10)
    const ctxKebersihan = document.getElementById('chartKebersihan')?.getContext('2d');
    if (ctxKebersihan) {
        chartKebersihan = new Chart(ctxKebersihan, {
            type: 'line',
            data: {
                labels: [0, 3, 5, 7, 10],
                datasets: [
                    {
                        label: 'Kotor',
                        data: [
                            { x: 0, y: 1.0 },
                            { x: 3, y: 1.0 },
                            { x: 7, y: 0.0 },
                            { x: 10, y: 0.0 },
                        ],
                        borderColor: '#d97706',
                        backgroundColor: 'rgba(217, 119, 6, 0.1)',
                        tension: 0,
                        borderWidth: 2.5,
                        fill: true,
                    },
                    {
                        label: 'Bersih',
                        data: [
                            { x: 0, y: 0.0 },
                            { x: 3, y: 0.0 },
                            { x: 7, y: 1.0 },
                            { x: 10, y: 1.0 },
                        ],
                        borderColor: '#059669',
                        backgroundColor: 'rgba(5, 150, 105, 0.1)',
                        tension: 0,
                        borderWidth: 2.5,
                        fill: true,
                    },
                    {
                        label: 'Input Posisi',
                        data: [
                            { x: kebersihan, y: muKebersihan.Kotor },
                            { x: kebersihan, y: muKebersihan.Bersih },
                        ],
                        borderColor: '#2563eb',
                        backgroundColor: '#2563eb',
                        pointRadius: 6,
                        pointHoverRadius: 8,
                        showLine: false,
                        type: 'scatter',
                    }
                ]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                scales: {
                    x: { type: 'linear', min: 0, max: 10, title: { display: true, text: 'Kebersihan (Skor 0-10)' } },
                    y: { min: 0, max: 1.05, title: { display: true, text: 'Derajat Keanggotaan (μ)' } }
                }
            }
        });
    }

    // 3. Kurva Jarak (Domain 0 - 10 km)
    const ctxJarak = document.getElementById('chartJarak')?.getContext('2d');
    if (ctxJarak) {
        chartJarak = new Chart(ctxJarak, {
            type: 'line',
            data: {
                labels: [0, 1, 3, 5, 10],
                datasets: [
                    {
                        label: 'Dekat',
                        data: [
                            { x: 0, y: 1.0 },
                            { x: 1, y: 1.0 },
                            { x: 5, y: 0.0 },
                            { x: 10, y: 0.0 },
                        ],
                        borderColor: '#0891b2',
                        backgroundColor: 'rgba(8, 145, 178, 0.1)',
                        tension: 0,
                        borderWidth: 2.5,
                        fill: true,
                    },
                    {
                        label: 'Jauh',
                        data: [
                            { x: 0, y: 0.0 },
                            { x: 1, y: 0.0 },
                            { x: 5, y: 1.0 },
                            { x: 10, y: 1.0 },
                        ],
                        borderColor: '#7c3aed',
                        backgroundColor: 'rgba(124, 58, 237, 0.1)',
                        tension: 0,
                        borderWidth: 2.5,
                        fill: true,
                    },
                    {
                        label: 'Input Posisi',
                        data: [
                            { x: jarak, y: muJarak.Dekat },
                            { x: jarak, y: muJarak.Jauh },
                        ],
                        borderColor: '#2563eb',
                        backgroundColor: '#2563eb',
                        pointRadius: 6,
                        pointHoverRadius: 8,
                        showLine: false,
                        type: 'scatter',
                    }
                ]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                scales: {
                    x: { type: 'linear', min: 0, max: 10, title: { display: true, text: 'Jarak (km)' } },
                    y: { min: 0, max: 1.05, title: { display: true, text: 'Derajat Keanggotaan (μ)' } }
                }
            }
        });
    }

    // 4. Kurva Output Rekomendasi (Domain 0 - 100)
    const ctxOutput = document.getElementById('chartOutput')?.getContext('2d');
    if (ctxOutput) {
        chartOutput = new Chart(ctxOutput, {
            type: 'line',
            data: {
                labels: [0, 20, 40, 60, 80, 100],
                datasets: [
                    {
                        label: 'Tidak Direkomendasikan (Linear Turun)',
                        data: [
                            { x: 0, y: 1.0 },
                            { x: 100, y: 0.0 },
                        ],
                        borderColor: '#ef4444',
                        backgroundColor: 'rgba(239, 68, 68, 0.1)',
                        tension: 0,
                        borderWidth: 2.5,
                        fill: true,
                    },
                    {
                        label: 'Direkomendasikan (Linear Naik)',
                        data: [
                            { x: 0, y: 0.0 },
                            { x: 100, y: 1.0 },
                        ],
                        borderColor: '#10b981',
                        backgroundColor: 'rgba(16, 185, 129, 0.1)',
                        tension: 0,
                        borderWidth: 2.5,
                        fill: true,
                    }
                ]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                scales: {
                    x: { type: 'linear', min: 0, max: 100, title: { display: true, text: 'Nilai Z (0 - 100)' } },
                    y: { min: 0, max: 1.05, title: { display: true, text: 'Derajat Keanggotaan (μ)' } }
                }
            }
        });
    }
}

function updateCharts(data) {
    const harga = data.input.harga;
    const kebersihan = data.input.kebersihan;
    const jarak = data.input.jarak;
    const muH = data.fuzzifikasi.harga;
    const muK = data.fuzzifikasi.kebersihan;
    const muJ = data.fuzzifikasi.jarak;

    if (chartHarga) {
        chartHarga.data.datasets[2].data = [
            { x: harga, y: muH.Murah },
            { x: harga, y: muH.Mahal }
        ];
        chartHarga.update();
    }

    if (chartKebersihan) {
        chartKebersihan.data.datasets[2].data = [
            { x: kebersihan, y: muK.Kotor },
            { x: kebersihan, y: muK.Bersih }
        ];
        chartKebersihan.update();
    }

    if (chartJarak) {
        chartJarak.data.datasets[2].data = [
            { x: jarak, y: muJ.Dekat },
            { x: jarak, y: muJ.Jauh }
        ];
        chartJarak.update();
    }
}
