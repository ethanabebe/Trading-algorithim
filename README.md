# Trading Algorithm Dashboard 📈

A sophisticated trading algorithm with a modern web interface inspired by Yahoo Finance. This application uses advanced statistical methods including Hurst ratios, Sharpe ratios, and mean reversion analysis to identify optimal trading opportunities.

## Features ✨

- **Advanced Trading Algorithm**: Leverages multiple statistical indicators including:
  - Hurst Ratio for trend/mean-reversion detection
  - Sharpe Ratio for risk-adjusted returns
  - Z-Score analysis for mean reversion signals
  - AR(1) model for price predictions
  - Half-life calculations for timing trades

- **Yahoo Finance-Style Interface**:
  - Real-time market indices tracking
  - Live ticker tape with trending stocks
  - Market movers (gainers/losers/most active)
  - Financial news integration
  - Interactive price charts

- **One-Click Analysis**: Simply click the "RUN ALGORITHM" button to:
  - Analyze multiple stocks
  - Identify the best trading opportunity
  - Get detailed metrics and predictions
  - View comprehensive analysis summary

## Prerequisites 📋

- Python 3.8 or higher
- pip (Python package manager)
- Modern web browser (Chrome, Firefox, Safari, Edge)

## Installation 🚀

### 1. Clone or Download the Project

```bash
cd /Users/ethanabebe/Trading-algorithim
```

### 2. Create a Virtual Environment (Recommended)

```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate

# On Windows:
# venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Verify Files

Ensure you have the following files:
- `app.py` - Flask backend
- `Tradingalgorithim3.py` - Core algorithm
- `company_tickers_exchange.json` - Company data
- `templates/index.html` - HTML template
- `static/css/style.css` - Styling
- `static/js/script.js` - Frontend JavaScript

## Running the Application 🏃‍♂️

### 1. Start the Flask Server

```bash
python app.py
```

You should see output like:
```
 * Running on http://127.0.0.1:5000
 * Debug mode: on
```

### 2. Access the Web Interface

Open your browser and navigate to:
```
http://localhost:5001
```

## Using the Application 📊

### Main Dashboard

1. **Market Overview**: View real-time market indices (S&P 500, Dow Jones, Nasdaq, etc.)
2. **Ticker Tape**: Watch live stock prices scroll across the top
3. **News Feed**: Stay updated with latest financial news
4. **Trending Stocks**: Monitor the most active stocks

### Running the Algorithm

1. Click the green **"RUN ALGORITHM"** button in the navigation bar
2. Wait for the analysis to complete (usually 10-30 seconds)
3. View the results:
   - **Top Recommendation**: The best stock to trade based on the algorithm
   - **Price Chart**: Historical prices with prediction
   - **Key Metrics**: Sharpe ratio, Hurst ratio, Z-score, etc.
   - **Analysis Summary**: Detailed explanation of the recommendation

### Understanding the Metrics

- **Sharpe Ratio**: Risk-adjusted return metric (higher is better)
- **Hurst Ratio**: 
  - < 0.5: Mean-reverting (good for our strategy)
  - = 0.5: Random walk
  - > 0.5: Trending
- **Z-Score**: Standard deviations from mean (|z| > 2 indicates strong signal)
- **Half-Life**: Expected days for price to revert to mean
- **Signal Strength**: Overall confidence in the recommendation (0-100%)

## Algorithm Strategy 🧠

The algorithm employs a mean-reversion strategy optimized for short-term trading:

1. **Screening**: Analyzes stocks for mean-reversion characteristics (Hurst < 0.5)
2. **Signal Detection**: Identifies stocks with significant deviation from mean (|Z-score| > 1)
3. **Risk Assessment**: Calculates Sharpe ratios for risk-adjusted returns
4. **Prediction**: Uses AR(1) model for next-day price forecast
5. **Recommendation**: Selects the optimal trade with shortest half-life

## Troubleshooting 🔧

### Common Issues

1. **ImportError for packages**:
   ```bash
   pip install --upgrade -r requirements.txt
   ```

2. **Port 5000 already in use**:
   - Change the port in `app.py`:
   ```python
   app.run(debug=True, port=5001)  # Use different port
   ```

3. **Algorithm takes too long**:
   - The algorithm analyzes multiple stocks; this is normal
   - Default timeout is set to handle typical analysis time

4. **No data for ticker**:
   - Some tickers may not have sufficient data
   - The algorithm will skip these automatically

### Performance Tips

- Run during market hours for most accurate data
- Close other applications using significant bandwidth
- Use a stable internet connection for real-time data

## Project Structure 📁

```
Trading-algorithim/
├── app.py                      # Flask backend server
├── Tradingalgorithim3.py       # Core trading algorithm
├── company_tickers_exchange.json # Stock ticker database
├── requirements.txt            # Python dependencies
├── README.md                   # This file
├── templates/
│   └── index.html             # Main web interface
└── static/
    ├── css/
    │   └── style.css          # Styling (dark theme)
    └── js/
        └── script.js          # Frontend JavaScript
```

## Advanced Configuration ⚙️

### Modifying Algorithm Parameters

Edit `Tradingalgorithim3.py`:
- Change analysis period: Modify `period` parameters
- Adjust risk-free rate: Update `rf_annual` in Sharpe calculations
- Modify company list: Edit the companies array in `comparecompanies()`

### Customizing the Interface

- **Colors/Theme**: Edit `static/css/style.css` CSS variables
- **Layout**: Modify `templates/index.html`
- **Features**: Add new sections in `static/js/script.js`

## Security Notes 🔒

- This is a development setup with debug mode enabled
- For production deployment:
  1. Set `debug=False` in `app.py`
  2. Use a production WSGI server (e.g., Gunicorn)
  3. Implement proper authentication
  4. Use environment variables for sensitive data

## Support & Contributing 🤝

For issues or questions:
1. Check the troubleshooting section
2. Review the code comments
3. Ensure all dependencies are installed correctly

## Disclaimer ⚠️

This is an educational project for algorithmic trading analysis. Always:
- Do your own research before making investment decisions
- Understand the risks involved in trading
- Consider consulting with financial advisors
- Never invest more than you can afford to lose

## License 📄

This project is for educational purposes. Use at your own risk.

---

**Happy Trading! 🚀**

*Remember: Past performance does not guarantee future results.*
