// ===========================
// Global Variables
// ===========================
let chartInstance = null;
let marketData = {};
let algorithmRunning = false;
let currentChartData = null;
let currentRecommendation = null;

// ===========================
// Initialize on DOM Load
// ===========================
document.addEventListener('DOMContentLoaded', function() {
    loadMarketData();
    setupEventListeners();
    startAutoRefresh();
});

// ===========================
// Event Listeners Setup
// ===========================
function setupEventListeners() {
    // Run Algorithm button
    document.getElementById('runAlgorithm').addEventListener('click', runTradingAlgorithm);
    
    // Close results button
    document.getElementById('closeResults').addEventListener('click', function() {
        document.getElementById('algorithmResults').style.display = 'none';
    });
    
    // Market movers tabs
    document.querySelectorAll('.tab-btn').forEach(btn => {
        btn.addEventListener('click', function() {
            document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
            this.classList.add('active');
            loadMoversData(this.dataset.tab);
        });
    });
    
    // Chart type buttons (delegate to handle dynamic elements)
    document.body.addEventListener('click', function(e) {
        if (e.target.classList.contains('chart-btn')) {
            document.querySelectorAll('.chart-btn').forEach(b => b.classList.remove('active'));
            e.target.classList.add('active');
            const chartType = e.target.dataset.chart;
            if (currentChartData && currentRecommendation) {
                switchChart(chartType);
            }
        }
    });
}

// ===========================
// Market Data Loading
// ===========================
async function loadMarketData() {
    try {
        const response = await fetch('/api/market-data');
        const data = await response.json();
        marketData = data;
        
        updateTickerTape(data.trending);
        updateIndices(data.indices);
        updateTrendingStocks(data.trending);
        updateNews(data.news);
        loadMoversData('gainers');
    } catch (error) {
        console.error('Error loading market data:', error);
    }
}

// ===========================
// Update UI Components
// ===========================
function updateTickerTape(stocks) {
    const container = document.getElementById('tickerContainer');
    const tickerHTML = stocks.map(stock => `
        <div class="ticker-item">
            <span class="ticker-symbol">${stock.symbol}</span>
            <span class="ticker-price">$${stock.price.toFixed(2)}</span>
            <span class="ticker-change ${stock.change >= 0 ? 'positive' : 'negative'}">
                ${stock.change >= 0 ? '+' : ''}${stock.change.toFixed(2)} (${stock.changePercent >= 0 ? '+' : ''}${stock.changePercent.toFixed(2)}%)
            </span>
        </div>
    `).join('');
    
    // Duplicate for continuous scroll
    container.innerHTML = tickerHTML + tickerHTML;
}

function updateIndices(indices) {
    const container = document.getElementById('indicesGrid');
    container.innerHTML = indices.map(index => `
        <div class="index-card">
            <div class="index-name">${index.name}</div>
            <div class="index-value">${index.price.toLocaleString()}</div>
            <div class="index-change ${index.change >= 0 ? 'positive' : 'negative'}">
                ${index.change >= 0 ? '▲' : '▼'} ${Math.abs(index.change).toFixed(2)} 
                (${index.changePercent >= 0 ? '+' : ''}${index.changePercent.toFixed(2)}%)
            </div>
        </div>
    `).join('');
}

function updateTrendingStocks(stocks) {
    const container = document.getElementById('trendingList');
    container.innerHTML = stocks.slice(0, 5).map(stock => `
        <div class="trending-item">
            <div class="trending-left">
                <div class="trending-symbol">${stock.symbol}</div>
                <div class="trending-volume">Vol: ${formatVolume(stock.volume)}</div>
            </div>
            <div class="trending-right">
                <div class="trending-price">$${stock.price.toFixed(2)}</div>
                <div class="trending-change ${stock.change >= 0 ? 'positive' : 'negative'}">
                    ${stock.change >= 0 ? '+' : ''}${stock.changePercent.toFixed(2)}%
                </div>
            </div>
        </div>
    `).join('');
}

function updateNews(newsItems) {
    const container = document.getElementById('newsList');
    container.innerHTML = newsItems.map(news => `
        <div class="news-item">
            <div class="news-meta">
                <span class="news-category">${news.category}</span>
                <span class="news-source">${news.source}</span>
                <span class="news-time">${news.time}</span>
            </div>
            <div class="news-title">${news.title}</div>
            <div class="news-excerpt">Market analysis and insights on current trends...</div>
        </div>
    `).join('');
}

function loadMoversData(type) {
    // Mock data for demonstration
    const moversData = {
        gainers: [
            { symbol: 'NVDA', price: 207.55, change: 12.45, changePercent: 6.38 },
            { symbol: 'TSLA', price: 289.91, change: 15.23, changePercent: 5.54 },
            { symbol: 'AMD', price: 145.67, change: 6.78, changePercent: 4.88 }
        ],
        losers: [
            { symbol: 'META', price: 456.23, change: -18.90, changePercent: -3.98 },
            { symbol: 'GOOGL', price: 142.56, change: -4.12, changePercent: -2.81 },
            { symbol: 'AAPL', price: 189.45, change: -3.56, changePercent: -1.84 }
        ],
        active: [
            { symbol: 'SPY', price: 485.67, change: 2.34, changePercent: 0.48 },
            { symbol: 'QQQ', price: 419.23, change: 3.45, changePercent: 0.83 },
            { symbol: 'NVDA', price: 207.55, change: 12.45, changePercent: 6.38 }
        ]
    };
    
    const container = document.getElementById('moversContent');
    const stocks = moversData[type] || [];
    
    container.innerHTML = stocks.map(stock => `
        <div class="trending-item">
            <div class="trending-left">
                <div class="trending-symbol">${stock.symbol}</div>
                <div class="trending-volume">High activity</div>
            </div>
            <div class="trending-right">
                <div class="trending-price">$${stock.price.toFixed(2)}</div>
                <div class="trending-change ${stock.change >= 0 ? 'positive' : 'negative'}">
                    ${stock.change >= 0 ? '+' : ''}${stock.changePercent.toFixed(2)}%
                </div>
            </div>
        </div>
    `).join('');
}

// ===========================
// Trading Algorithm
// ===========================
async function runTradingAlgorithm() {
    if (algorithmRunning) return;
    
    algorithmRunning = true;
    const loadingModal = document.getElementById('loadingModal');
    const resultsSection = document.getElementById('algorithmResults');
    const runButton = document.getElementById('runAlgorithm');
    
    // Show loading
    loadingModal.classList.add('active');
    runButton.disabled = true;
    runButton.innerHTML = '<i class="fas fa-spinner fa-spin"></i> ANALYZING...';
    
    try {
        const response = await fetch('/api/run-algorithm', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            }
        });
        
        const result = await response.json();
        
        if (result.success) {
            displayAlgorithmResults(result);
            resultsSection.style.display = 'block';
            resultsSection.scrollIntoView({ behavior: 'smooth' });
        } else {
            showError('Algorithm analysis failed: ' + (result.error || 'Unknown error'));
        }
    } catch (error) {
        console.error('Error running algorithm:', error);
        showError('Failed to run algorithm. Please check the server connection.');
    } finally {
        loadingModal.classList.remove('active');
        runButton.disabled = false;
        runButton.innerHTML = '<i class="fas fa-play"></i> RUN ALGORITHM';
        algorithmRunning = false;
    }
}

function displayAlgorithmResults(result) {
    const rec = result.recommendation;
    
    // Store data for chart switching
    currentChartData = result.chartData;
    currentRecommendation = rec;
    
    // Reset chart buttons to default
    document.querySelectorAll('.chart-btn').forEach(b => b.classList.remove('active'));
    document.querySelector('.chart-btn[data-chart="price"]').classList.add('active');
    
    // Update recommendation details
    document.getElementById('recommendationDetails').innerHTML = `
        <div class="detail-item">
            <span class="detail-label">Recommended Stock</span>
            <span class="detail-value">${rec.ticker}</span>
        </div>
        <div class="detail-item">
            <span class="detail-label">Current Price</span>
            <span class="detail-value">$${rec.currentPrice.toFixed(2)}</span>
        </div>
        <div class="detail-item">
            <span class="detail-label">Target Price</span>
            <span class="detail-value">$${rec.nextDayPrediction.toFixed(2)}</span>
        </div>
        <div class="detail-item">
            <span class="detail-label">Expected Return</span>
            <span class="detail-value ${rec.nextDayPrediction > rec.currentPrice ? 'positive' : 'negative'}">
                ${((rec.nextDayPrediction - rec.currentPrice) / rec.currentPrice * 100).toFixed(2)}%
            </span>
        </div>
        <div class="detail-item">
            <span class="detail-label">Companies Scanned</span>
            <span class="detail-value">${rec.totalScanned || 'Multiple'}</span>
        </div>
        <div class="detail-item">
            <span class="detail-label">Top Candidates</span>
            <span class="detail-value" style="font-size: 12px">${rec.companiesAnalyzed ? rec.companiesAnalyzed.join(', ') : 'Various'}</span>
        </div>
    `;
    
    // Update metrics grid
    document.getElementById('metricsGrid').innerHTML = `
        <div class="metric-card">
            <div class="metric-label">Sharpe Ratio</div>
            <div class="metric-value">${rec.sharpeRatio.toFixed(3)}</div>
        </div>
        <div class="metric-card">
            <div class="metric-label">Hurst Ratio</div>
            <div class="metric-value">${rec.hurstRatio.toFixed(3)}</div>
        </div>
        <div class="metric-card">
            <div class="metric-label">Z-Score</div>
            <div class="metric-value">${rec.zScore.toFixed(3)}</div>
        </div>
        <div class="metric-card">
            <div class="metric-label">Half Life</div>
            <div class="metric-value">${rec.halfLife.toFixed(1)} days</div>
        </div>
        <div class="metric-card">
            <div class="metric-label">Mean Value</div>
            <div class="metric-value">$${rec.meanValue.toFixed(2)}</div>
        </div>
        <div class="metric-card">
            <div class="metric-label">Signal Strength</div>
            <div class="metric-value">${calculateSignalStrength(rec)}%</div>
        </div>
    `;
    
    // Update summary
    document.getElementById('summaryCard').innerHTML = `
        <h4>Algorithm Analysis Summary</h4>
        <p>${rec.summary}</p>
    `;
    
    // Create chart
    createPriceChart(result.chartData, rec);
}

function createPriceChart(chartData, recommendation) {
    const ctx = document.getElementById('priceChart').getContext('2d');
    
    // Destroy existing chart if it exists
    if (chartInstance) {
        chartInstance.destroy();
    }
    
    // Add prediction point
    const dates = [...chartData.dates, 'Next Day'];
    const prices = [...chartData.prices, recommendation.nextDayPrediction];
    
    chartInstance = new Chart(ctx, {
        type: 'line',
        data: {
            labels: dates,
            datasets: [{
                label: 'Stock Price',
                data: prices,
                borderColor: '#4a90e2',
                backgroundColor: 'rgba(74, 144, 226, 0.1)',
                borderWidth: 2,
                tension: 0.4,
                fill: true,
                pointRadius: 1,
                pointHoverRadius: 5
            }, {
                label: 'Mean Value',
                data: Array(dates.length).fill(recommendation.meanValue),
                borderColor: '#00d395',
                borderWidth: 2,
                borderDash: [5, 5],
                fill: false,
                pointRadius: 0
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    display: true,
                    labels: {
                        color: '#a0a9c9',
                        font: {
                            size: 12
                        }
                    }
                },
                title: {
                    display: true,
                    text: `${recommendation.ticker} - Price Analysis & Prediction`,
                    color: '#ffffff',
                    font: {
                        size: 16,
                        weight: 'bold'
                    }
                }
            },
            scales: {
                x: {
                    display: true,
                    grid: {
                        color: 'rgba(42, 51, 82, 0.5)'
                    },
                    ticks: {
                        color: '#a0a9c9',
                        maxTicksLimit: 10,
                        callback: function(value, index) {
                            if (index === this.chart.data.labels.length - 1) {
                                return 'Prediction';
                            }
                            return this.chart.data.labels[index];
                        }
                    }
                },
                y: {
                    display: true,
                    grid: {
                        color: 'rgba(42, 51, 82, 0.5)'
                    },
                    ticks: {
                        color: '#a0a9c9',
                        callback: function(value) {
                            return '$' + value.toFixed(2);
                        }
                    }
                }
            }
        }
    });
}

// ===========================
// Chart Switching Functions
// ===========================
function switchChart(chartType) {
    switch(chartType) {
        case 'price':
            createPriceChart(currentChartData, currentRecommendation);
            break;
        case 'candlestick':
            createCandlestickChart(currentChartData, currentRecommendation);
            break;
        case 'sharpe':
            createSharpeChart(currentChartData, currentRecommendation);
            break;
        case 'volume':
            createVolumeChart(currentChartData, currentRecommendation);
            break;
        case 'technical':
            createTechnicalChart(currentChartData, currentRecommendation);
            break;
    }
}

function createCandlestickChart(chartData, recommendation) {
    const ctx = document.getElementById('priceChart').getContext('2d');
    
    if (chartInstance) {
        chartInstance.destroy();
    }
    
    // Use real OHLC data if available, otherwise simulate
    const highs = chartData.high && chartData.high.length > 0 ? 
        chartData.high : chartData.prices.map(p => p * (1 + Math.random() * 0.02));
    const lows = chartData.low && chartData.low.length > 0 ? 
        chartData.low : chartData.prices.map(p => p * (1 - Math.random() * 0.02));
    const opens = chartData.open && chartData.open.length > 0 ? 
        chartData.open : chartData.prices.map((p, i) => i > 0 ? chartData.prices[i-1] : p);
    
    // Create a multi-dataset chart to simulate candlesticks
    chartInstance = new Chart(ctx, {
        type: 'line',
        data: {
            labels: chartData.dates,
            datasets: [{
                label: 'Close',
                data: chartData.prices,
                borderColor: '#4a90e2',
                backgroundColor: 'rgba(74, 144, 226, 0.1)',
                borderWidth: 2,
                fill: false,
                pointRadius: 1,
                pointHoverRadius: 5
            }, {
                label: 'High',
                data: highs,
                borderColor: '#00d395',
                borderWidth: 1,
                borderDash: [2, 2],
                fill: false,
                pointRadius: 0
            }, {
                label: 'Low',
                data: lows,
                borderColor: '#ff3860',
                borderWidth: 1,
                borderDash: [2, 2],
                fill: '-1',
                backgroundColor: 'rgba(74, 144, 226, 0.05)',
                pointRadius: 0
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            interaction: {
                mode: 'index',
                intersect: false
            },
            plugins: {
                legend: {
                    display: true,
                    labels: { color: '#a0a9c9' }
                },
                title: {
                    display: true,
                    text: `${recommendation.ticker} - Price Range Analysis`,
                    color: '#ffffff',
                    font: { size: 16, weight: 'bold' }
                }
            },
            scales: {
                x: {
                    grid: { color: 'rgba(42, 51, 82, 0.5)' },
                    ticks: { color: '#a0a9c9', maxTicksLimit: 10 }
                },
                y: {
                    grid: { color: 'rgba(42, 51, 82, 0.5)' },
                    ticks: {
                        color: '#a0a9c9',
                        callback: function(value) {
                            return '$' + value.toFixed(2);
                        }
                    }
                }
            }
        }
    });
}

function createSharpeChart(chartData, recommendation) {
    const ctx = document.getElementById('priceChart').getContext('2d');
    
    if (chartInstance) {
        chartInstance.destroy();
    }
    
    // Calculate daily returns and z-scores
    const returns = [];
    const zScores = [];
    for (let i = 1; i < chartData.prices.length; i++) {
        const dailyReturn = (chartData.prices[i] - chartData.prices[i-1]) / chartData.prices[i-1];
        returns.push(dailyReturn);
    }
    
    const mean = returns.reduce((a, b) => a + b, 0) / returns.length;
    const std = Math.sqrt(returns.map(r => Math.pow(r - mean, 2)).reduce((a, b) => a + b, 0) / returns.length);
    
    for (let i = 0; i < returns.length; i++) {
        zScores.push((returns[i] - mean) / std);
    }
    
    chartInstance = new Chart(ctx, {
        type: 'line',
        data: {
            labels: chartData.dates.slice(1),
            datasets: [{
                label: 'Sharpe Ratio Z-Score',
                data: zScores,
                borderColor: '#00d395',
                backgroundColor: 'rgba(0, 211, 149, 0.1)',
                borderWidth: 2,
                tension: 0.4,
                fill: true
            }, {
                label: 'Zero Line',
                data: Array(zScores.length).fill(0),
                borderColor: '#ff3860',
                borderWidth: 1,
                borderDash: [5, 5],
                fill: false,
                pointRadius: 0
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    display: true,
                    labels: { color: '#a0a9c9' }
                },
                title: {
                    display: true,
                    text: `${recommendation.ticker} - Sharpe Ratio Series (Z-Score)`,
                    color: '#ffffff',
                    font: { size: 16, weight: 'bold' }
                }
            },
            scales: {
                x: {
                    grid: { color: 'rgba(42, 51, 82, 0.5)' },
                    ticks: { color: '#a0a9c9', maxTicksLimit: 10 }
                },
                y: {
                    grid: { color: 'rgba(42, 51, 82, 0.5)' },
                    ticks: { color: '#a0a9c9' },
                    title: {
                        display: true,
                        text: 'Z-Score',
                        color: '#a0a9c9'
                    }
                }
            }
        }
    });
}

function createVolumeChart(chartData, recommendation) {
    const ctx = document.getElementById('priceChart').getContext('2d');
    
    if (chartInstance) {
        chartInstance.destroy();
    }
    
    // Create volume bars with colors based on price movement
    const volumeColors = chartData.prices.map((price, i) => {
        if (i === 0) return 'rgba(74, 144, 226, 0.7)';
        return price > chartData.prices[i-1] ? 'rgba(0, 211, 149, 0.7)' : 'rgba(255, 56, 96, 0.7)';
    });
    
    chartInstance = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: chartData.dates,
            datasets: [{
                label: 'Volume',
                data: chartData.volumes,
                backgroundColor: volumeColors,
                borderColor: volumeColors.map(c => c.replace('0.7', '1')),
                borderWidth: 1
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    display: true,
                    labels: { color: '#a0a9c9' }
                },
                title: {
                    display: true,
                    text: `${recommendation.ticker} - Volume Analysis`,
                    color: '#ffffff',
                    font: { size: 16, weight: 'bold' }
                }
            },
            scales: {
                x: {
                    grid: { color: 'rgba(42, 51, 82, 0.5)' },
                    ticks: { color: '#a0a9c9', maxTicksLimit: 10 }
                },
                y: {
                    grid: { color: 'rgba(42, 51, 82, 0.5)' },
                    ticks: {
                        color: '#a0a9c9',
                        callback: function(value) {
                            return formatVolume(value);
                        }
                    },
                    title: {
                        display: true,
                        text: 'Volume',
                        color: '#a0a9c9'
                    }
                }
            }
        }
    });
}

function createTechnicalChart(chartData, recommendation) {
    const ctx = document.getElementById('priceChart').getContext('2d');
    
    if (chartInstance) {
        chartInstance.destroy();
    }
    
    // Calculate moving averages
    const ma5 = calculateMovingAverage(chartData.prices, 5);
    const ma20 = calculateMovingAverage(chartData.prices, 20);
    const ma50 = calculateMovingAverage(chartData.prices, 50);
    
    // Calculate Bollinger Bands
    const bb = calculateBollingerBands(chartData.prices, 20);
    
    chartInstance = new Chart(ctx, {
        type: 'line',
        data: {
            labels: chartData.dates,
            datasets: [{
                label: 'Price',
                data: chartData.prices,
                borderColor: '#4a90e2',
                backgroundColor: 'rgba(74, 144, 226, 0.05)',
                borderWidth: 2,
                tension: 0.1,
                fill: false,
                pointRadius: 0
            }, {
                label: 'MA(5)',
                data: ma5,
                borderColor: '#00d395',
                borderWidth: 1,
                fill: false,
                pointRadius: 0
            }, {
                label: 'MA(20)',
                data: ma20,
                borderColor: '#ffb700',
                borderWidth: 1,
                fill: false,
                pointRadius: 0
            }, {
                label: 'MA(50)',
                data: ma50,
                borderColor: '#ff3860',
                borderWidth: 1,
                fill: false,
                pointRadius: 0
            }, {
                label: 'Upper Band',
                data: bb.upper,
                borderColor: 'rgba(160, 169, 201, 0.5)',
                borderWidth: 1,
                borderDash: [5, 5],
                fill: false,
                pointRadius: 0
            }, {
                label: 'Lower Band',
                data: bb.lower,
                borderColor: 'rgba(160, 169, 201, 0.5)',
                borderWidth: 1,
                borderDash: [5, 5],
                fill: false,
                pointRadius: 0
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            interaction: {
                mode: 'index',
                intersect: false
            },
            plugins: {
                legend: {
                    display: true,
                    labels: { color: '#a0a9c9' }
                },
                title: {
                    display: true,
                    text: `${recommendation.ticker} - Technical Indicators`,
                    color: '#ffffff',
                    font: { size: 16, weight: 'bold' }
                }
            },
            scales: {
                x: {
                    grid: { color: 'rgba(42, 51, 82, 0.5)' },
                    ticks: { color: '#a0a9c9', maxTicksLimit: 10 }
                },
                y: {
                    grid: { color: 'rgba(42, 51, 82, 0.5)' },
                    ticks: {
                        color: '#a0a9c9',
                        callback: function(value) {
                            return '$' + value.toFixed(2);
                        }
                    }
                }
            }
        }
    });
}

function calculateMovingAverage(data, period) {
    const ma = [];
    for (let i = 0; i < data.length; i++) {
        if (i < period - 1) {
            ma.push(null);
        } else {
            const sum = data.slice(i - period + 1, i + 1).reduce((a, b) => a + b, 0);
            ma.push(sum / period);
        }
    }
    return ma;
}

function calculateBollingerBands(data, period) {
    const ma = calculateMovingAverage(data, period);
    const upper = [];
    const lower = [];
    
    for (let i = 0; i < data.length; i++) {
        if (i < period - 1) {
            upper.push(null);
            lower.push(null);
        } else {
            const slice = data.slice(i - period + 1, i + 1);
            const avg = ma[i];
            const std = Math.sqrt(slice.map(x => Math.pow(x - avg, 2)).reduce((a, b) => a + b, 0) / period);
            upper.push(avg + 2 * std);
            lower.push(avg - 2 * std);
        }
    }
    
    return { upper, lower };
}

// ===========================
// Helper Functions
// ===========================
function formatVolume(volume) {
    if (volume >= 1e9) return (volume / 1e9).toFixed(2) + 'B';
    if (volume >= 1e6) return (volume / 1e6).toFixed(2) + 'M';
    if (volume >= 1e3) return (volume / 1e3).toFixed(2) + 'K';
    return volume.toString();
}

function calculateSignalStrength(rec) {
    // Simple signal strength calculation based on multiple factors
    let strength = 50; // Base strength
    
    // Sharpe ratio contribution
    if (rec.sharpeRatio > 1) strength += 15;
    else if (rec.sharpeRatio > 0.5) strength += 10;
    else if (rec.sharpeRatio > 0) strength += 5;
    
    // Z-score contribution
    if (Math.abs(rec.zScore) > 2) strength += 15;
    else if (Math.abs(rec.zScore) > 1) strength += 10;
    
    // Hurst ratio contribution (mean reverting if < 0.5)
    if (rec.hurstRatio < 0.5) strength += 10;
    
    // Price deviation from mean
    const deviation = Math.abs((rec.currentPrice - rec.meanValue) / rec.meanValue);
    if (deviation > 0.1) strength += 10;
    
    return Math.min(strength, 100);
}

function showError(message) {
    // Create error toast notification
    const toast = document.createElement('div');
    toast.className = 'error-toast';
    toast.innerHTML = `
        <i class="fas fa-exclamation-circle"></i>
        <span>${message}</span>
    `;
    toast.style.cssText = `
        position: fixed;
        bottom: 20px;
        right: 20px;
        background: #ff3860;
        color: white;
        padding: 15px 20px;
        border-radius: 8px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.3);
        z-index: 10000;
        animation: slideIn 0.3s ease-out;
        display: flex;
        align-items: center;
        gap: 10px;
    `;
    
    document.body.appendChild(toast);
    
    setTimeout(() => {
        toast.style.animation = 'slideOut 0.3s ease-out';
        setTimeout(() => toast.remove(), 300);
    }, 5000);
}

// ===========================
// Auto Refresh
// ===========================
function startAutoRefresh() {
    // Refresh market data every 30 seconds
    setInterval(() => {
        if (!algorithmRunning) {
            loadMarketData();
        }
    }, 30000);
}

// ===========================
// Add animation keyframes
// ===========================
const style = document.createElement('style');
style.textContent = `
    @keyframes slideIn {
        from {
            transform: translateX(100%);
            opacity: 0;
        }
        to {
            transform: translateX(0);
            opacity: 1;
        }
    }
    
    @keyframes slideOut {
        from {
            transform: translateX(0);
            opacity: 1;
        }
        to {
            transform: translateX(100%);
            opacity: 0;
        }
    }
`;
document.head.appendChild(style);
