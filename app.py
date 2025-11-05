#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Flask Backend for Trading Algorithm
"""

# Set matplotlib backend before any imports that use it
import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend for web server
import matplotlib.pyplot as plt
plt.ioff()  # Turn off interactive mode

from flask import Flask, render_template, jsonify, request
from flask_cors import CORS
import json
import yfinance as yf
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import requests
import traceback
import os

# Import the safe wrapper instead of the module directly
from algorithm_wrapper import companydata

app = Flask(__name__)
CORS(app)

# Cache for market data to reduce API calls
market_cache = {}
cache_timestamp = {}
CACHE_DURATION = 300  # 5 minutes in seconds

def get_cached_data(key, fetcher, *args):
    """Helper function to cache data for 5 minutes"""
    current_time = datetime.now().timestamp()
    if key in cache_timestamp and current_time - cache_timestamp[key] < CACHE_DURATION:
        return market_cache.get(key)
    
    data = fetcher(*args)
    market_cache[key] = data
    cache_timestamp[key] = current_time
    return data

def get_market_indices():
    """Get major market indices data"""
    indices = {
        '^GSPC': 'S&P 500',
        '^DJI': 'Dow Jones',
        '^IXIC': 'Nasdaq',
        '^RUT': 'Russell 2000',
        '^VIX': 'VIX',
        'GC=F': 'Gold',
        'CL=F': 'Crude Oil',
        'BTC-USD': 'Bitcoin'
    }
    
    def fetch_indices():
        data = []
        for symbol, name in indices.items():
            try:
                ticker = yf.Ticker(symbol)
                info = ticker.history(period='1d')
                if not info.empty:
                    current = info['Close'].iloc[-1]
                    prev_close = ticker.history(period='2d')['Close'].iloc[0] if len(ticker.history(period='2d')) > 1 else current
                    change = current - prev_close
                    change_pct = (change / prev_close) * 100 if prev_close != 0 else 0
                    data.append({
                        'symbol': symbol,
                        'name': name,
                        'price': round(current, 2),
                        'change': round(change, 2),
                        'changePercent': round(change_pct, 2)
                    })
            except:
                continue
        return data
    
    return get_cached_data('indices', fetch_indices)

def get_trending_stocks():
    """Get trending stocks"""
    def fetch_trending():
        trending_tickers = ['NVDA', 'TSLA', 'AAPL', 'AMZN', 'META', 'MSFT', 'GOOGL', 'JPM', 'GS', 'BAC']
        data = []
        for symbol in trending_tickers:
            try:
                ticker = yf.Ticker(symbol)
                info = ticker.history(period='1d')
                if not info.empty:
                    current = info['Close'].iloc[-1]
                    prev_close = ticker.history(period='2d')['Close'].iloc[0] if len(ticker.history(period='2d')) > 1 else current
                    change = current - prev_close
                    change_pct = (change / prev_close) * 100 if prev_close != 0 else 0
                    
                    # Get volume
                    volume = info['Volume'].iloc[-1]
                    
                    data.append({
                        'symbol': symbol,
                        'price': round(current, 2),
                        'change': round(change, 2),
                        'changePercent': round(change_pct, 2),
                        'volume': int(volume)
                    })
            except:
                continue
        return data
    
    return get_cached_data('trending', fetch_trending)

def get_market_news():
    """Get latest financial news"""
    # Using static news for demo - in production, integrate with a news API
    news = [
        {
            'title': 'Fed Signals Potential Rate Changes Ahead',
            'source': 'Financial Times',
            'time': '2 hours ago',
            'category': 'Markets',
            'url': '#'
        },
        {
            'title': 'Tech Stocks Rally on Strong Earnings Reports',
            'source': 'Wall Street Journal',
            'time': '3 hours ago',
            'category': 'Technology',
            'url': '#'
        },
        {
            'title': 'Oil Prices Rise Amid Supply Concerns',
            'source': 'Bloomberg',
            'time': '4 hours ago',
            'category': 'Commodities',
            'url': '#'
        },
        {
            'title': 'Bitcoin Surges Past Key Resistance Level',
            'source': 'CoinDesk',
            'time': '5 hours ago',
            'category': 'Crypto',
            'url': '#'
        },
        {
            'title': 'Banking Sector Shows Strong Recovery Signs',
            'source': 'Reuters',
            'time': '6 hours ago',
            'category': 'Banking',
            'url': '#'
        }
    ]
    return news

@app.route('/')
def index():
    """Main page"""
    return render_template('index.html')

@app.route('/api/market-data')
def market_data():
    """API endpoint for market data"""
    try:
        data = {
            'indices': get_market_indices(),
            'trending': get_trending_stocks(),
            'news': get_market_news(),
            'timestamp': datetime.now().isoformat()
        }
        return jsonify(data)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/run-algorithm', methods=['POST'])
def run_algorithm():
    """Run the main trading algorithm using actual runloop() and reccomendcompany() logic"""
    try:
        # Set matplotlib to non-interactive mode for this request
        import matplotlib
        matplotlib.use('Agg')
        import matplotlib.pyplot as plt
        plt.ioff()
        
        # Patch plt.show to prevent GUI popups
        original_show = plt.show
        def noop_show(*args, **kwargs):
            pass
        plt.show = noop_show
        
        # Get recommended companies using the actual algorithm
        print("Starting algorithm...")
        print("Running runloop() to scan companies (this may take 30-60 seconds)...")
        
        try:
            # Step 1: Run runloop() to get all companies with Hurst ratios
            # This replicates what reccomendcompany() does internally
            runloop_data = companydata.runloop(limit=320)  # Use your default limit
            
            print(f"Scanned {len(runloop_data)} companies")
            
            # Step 2: Filter companies based on reccomendcompany() criteria:
            # - Hurst ratio < 0.5 (mean-reverting)
            # - |z_score| >= 1 (significant deviation from mean)
            recommended_companies = []
            for i, row in enumerate(runloop_data):
                try:
                    ticker = row[0] if isinstance(row[0], str) else str(row[0])
                    hurst_ratio = float(row[1]) if len(row) > 1 else float('nan')
                    
                    # Check if Hurst < 0.5 (mean-reverting)
                    if np.isfinite(hurst_ratio) and hurst_ratio < 0.5:
                        # Check z_score
                        z_score = companydata.reversiontomean_zscore(ticker, "15d")
                        if np.isfinite(z_score) and abs(z_score) >= 1:
                            recommended_companies.append(ticker)
                            print(f"Found candidate: {ticker} (H={hurst_ratio:.3f}, Z={z_score:.3f})")
                except Exception as e:
                    continue  # Skip problematic companies
            
            print(f"Found {len(recommended_companies)} recommended companies")
            
            if not recommended_companies or len(recommended_companies) == 0:
                print("No companies met criteria, using fallback...")
                # Fallback: try with less strict criteria
                for i, row in enumerate(runloop_data[:50]):  # Check first 50
                    try:
                        ticker = row[0] if isinstance(row[0], str) else str(row[0])
                        hurst_ratio = float(row[1]) if len(row) > 1 else float('nan')
                        if np.isfinite(hurst_ratio) and hurst_ratio < 0.6:
                            recommended_companies.append(ticker)
                            if len(recommended_companies) >= 5:
                                break
                    except:
                        continue
                
                if not recommended_companies:
                    print("Still no companies, using defaults...")
                    recommended_companies = ["GS", "JPM", "MS", "BAC", "C"]
            
        except Exception as e:
            print(f"Error in algorithm: {e}")
            print(traceback.format_exc())
            recommended_companies = ["GS", "JPM", "MS", "BAC", "C"]
        finally:
            # Restore plt.show
            plt.show = original_show
        
        # Step 3: Compare companies (replicate comparecompanies() logic)
        # Find the best company by minimum half-life
        print(f"Comparing {len(recommended_companies)} companies to find best...")
        companies = recommended_companies[:20]  # Limit for performance
        halflives = []
        for company in companies:
            try:
                hl = companydata.returnhalflife(company)
                halflives.append(hl if np.isfinite(hl) else float('inf'))
            except Exception as e:
                print(f"Error calculating halflife for {company}: {e}")
                halflives.append(float('inf'))
        
        paired = list(zip(companies, halflives))
        if not paired or all(h == float('inf') for _, h in paired):
            # Fallback if all halflives are invalid
            best_company = companies[0] if companies else "GS"
            best_halflife = 3.5  # Default
        else:
            best_company, best_halflife = min(paired, key=lambda x: x[1])
        
        print(f"Best company selected: {best_company} (halflife: {best_halflife:.2f} days)")
        
        # Get analysis data
        current_price = float(companydata.findclose(best_company, "15d").iloc[-1])
        mean_value = float(companydata.findclose(best_company, "15d").mean())
        sharpe = float(companydata.sharpe_ratio(best_company, period="1y"))
        hurst = companydata.calculateHurstratios(best_company)
        z_score = companydata.reversiontomean_zscore(best_company, "15d")
        
        # Get prediction without plotting (we'll create charts in the frontend)
        # Calculate next day prediction using the same logic but without plotting
        try:
            # Get close prices for regression
            y_series = companydata.findclose(best_company, "15d")
            if y_series is not None and len(y_series) >= 3:
                y_series = y_series.dropna()
                y = y_series.values.astype(float)
                n = len(y)
                
                # Targets and regressors
                y_t = y[:-1]  # 0..n-2
                y_tp1 = y[1:]  # 1..n-1
                
                # OLS with intercept: y_{t+1} = a + b * y_t
                X = np.column_stack([np.ones_like(y_t), y_t])
                beta, *_ = np.linalg.lstsq(X, y_tp1, rcond=None)
                a, b = map(float, beta)
                
                # One-step-ahead forecast from last observed y_{n-1}
                next_day_pred = float(a + b * y[-1])
            else:
                # Fallback if not enough data
                next_day_pred = current_price * 1.01
                
        except Exception as e:
            print(f"Prediction calculation error: {e}")
            next_day_pred = current_price * 1.01  # Fallback prediction
        
        # Generate summary for the specific best_company (same company used throughout)
        # This matches the logic from comparecompanies() and summary()
        try:
            # Get data for summary using the same best_company
            prices = companydata.findclose(best_company, "15d")
            if prices is not None and not prices.empty:
                summary_current_price = float(prices.iloc[-1])
                summary_mean_value = float(prices.mean())
                sd = float(prices.std(ddof=1))
                
                # Calculate metrics (same as summary() function)
                expected_return = float((summary_mean_value - summary_current_price) / summary_current_price * 100.0)
                summary_sharpe = float(companydata.sharpe_ratio(best_company, period="15d"))
                stop_loss_level = float(summary_current_price - 2.0 * sd)
                deviation_pct = float(abs((summary_current_price - summary_mean_value) / summary_mean_value) * 100.0) if summary_mean_value != 0 else float("nan")
                period = "15 days"
                
                direction = "upside" if expected_return > 0 else "downside"
                
                # Build summary string (matches summary() function format)
                summary = (
                    f"\nWith an investment in {best_company}, you can expect an estimated {direction} of {abs(expected_return):.2f}% "
                    f"based on its recent mean-reversion behavior. We estimate that this reversion to the mean will occur within "
                    f"approximately {best_halflife:.1f} trading days, based on the calculated half-life of mean reversion.\n\n"
                    f"The company's intrinsic (mean) value over the past {period} is estimated at ${summary_mean_value:.2f}, "
                    f"while it currently trades at ${summary_current_price:.2f}. This suggests the stock is currently trading at a "
                    f"{deviation_pct:.2f}% {'premium' if summary_current_price > summary_mean_value else 'discount'} to its average valuation.\n\n"
                    f"With an investment in this company, you take on the inherent risk of price volatility relative to its expected return, "
                    f"as reflected by its Sharpe ratio — a measure of risk-adjusted performance. The company has a Sharpe ratio of {summary_sharpe:.2f}, "
                    f"indicating that for each unit of risk, the stock historically delivered {summary_sharpe:.2f} units of excess return above the risk-free rate.\n\n"
                    f"We recommend setting a stop-loss near ${stop_loss_level:.2f}, which corresponds to roughly two standard deviations "
                    f"(${2*sd:.2f}) below the current price (${summary_current_price:.2f}). This provides protection against rare but severe deviations "
                    f"from the expected mean-reversion trajectory.\n"
                )
            else:
                summary = f"Analysis complete for {best_company}. Based on mean-reversion analysis, this stock shows promising characteristics."
        except Exception as e:
            print(f"Error generating summary: {e}")
            summary = f"Recommended stock: {best_company} based on algorithmic analysis. Selected from {len(recommended_companies)} candidates."
        
        # Get historical data for chart
        hist_data = companydata.getdata(best_company, "3mo")
        
        # Get additional data for different chart types
        chart_data = {
            'dates': hist_data.index.strftime('%Y-%m-%d').tolist(),
            'prices': hist_data['Close'].tolist(),
            'volumes': hist_data['Volume'].tolist(),
            'open': hist_data['Open'].tolist() if 'Open' in hist_data else [],
            'high': hist_data['High'].tolist() if 'High' in hist_data else [],
            'low': hist_data['Low'].tolist() if 'Low' in hist_data else [],
        }
        
        # Add sharpe series data
        try:
            close_series = hist_data['Close']
            returns = close_series.pct_change().dropna()
            rf_daily = 0.04 / 252.0
            excess_returns = returns - rf_daily
            if excess_returns.std() != 0:
                sharpe_series = (excess_returns / excess_returns.std()).tolist()
            else:
                sharpe_series = []
            chart_data['sharpe_series'] = sharpe_series
        except:
            chart_data['sharpe_series'] = []
        
        result = {
            'success': True,
            'recommendation': {
                'ticker': best_company,
                'currentPrice': current_price,
                'meanValue': mean_value,
                'sharpeRatio': sharpe,
                'hurstRatio': hurst,
                'zScore': z_score,
                'halfLife': best_halflife,
                'nextDayPrediction': next_day_pred,
                'summary': summary,
                'totalScanned': len(recommended_companies),
                'companiesAnalyzed': companies[:5]  # Show first 5 companies analyzed
            },
            'chartData': chart_data,
            'allCompanies': [
                {
                    'ticker': c, 
                    'halfLife': hl,
                    'zScore': companydata.reversiontomean_zscore(c, "15d")
                } 
                for c, hl in paired
            ]
        }
        
        return jsonify(result)
        
    except Exception as e:
        print(f"Error in algorithm: {str(e)}")
        print(traceback.format_exc())
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/stock/<ticker>')
def get_stock_data(ticker):
    """Get data for a specific stock"""
    try:
        ticker_obj = yf.Ticker(ticker)
        info = ticker_obj.info
        hist = ticker_obj.history(period='1mo')
        
        current_price = hist['Close'].iloc[-1] if not hist.empty else 0
        prev_close = hist['Close'].iloc[-2] if len(hist) > 1 else current_price
        change = current_price - prev_close
        change_pct = (change / prev_close) * 100 if prev_close != 0 else 0
        
        data = {
            'symbol': ticker,
            'name': info.get('longName', ticker),
            'price': round(current_price, 2),
            'change': round(change, 2),
            'changePercent': round(change_pct, 2),
            'dayHigh': round(info.get('dayHigh', 0), 2),
            'dayLow': round(info.get('dayLow', 0), 2),
            'volume': info.get('volume', 0),
            'marketCap': info.get('marketCap', 0),
            'pe': round(info.get('trailingPE', 0), 2) if info.get('trailingPE') else None,
            'history': {
                'dates': hist.index.strftime('%Y-%m-%d').tolist(),
                'prices': hist['Close'].tolist()
            }
        }
        return jsonify(data)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/search')
def search_stocks():
    """Search for stocks"""
    query = request.args.get('q', '').upper()
    if not query:
        return jsonify([])
    
    try:
        # Load company data
        with open('company_tickers_exchange.json', 'r') as f:
            companies = json.load(f)
        
        # Search in company data
        results = []
        for company in companies['data'][:100]:  # Limit search for performance
            if len(company) > 2:
                ticker = company[2]
                name = company[1]
                if query in ticker or query in name.upper():
                    results.append({
                        'ticker': ticker,
                        'name': name,
                        'exchange': company[3] if len(company) > 3 else 'Unknown'
                    })
            if len(results) >= 10:
                break
        
        return jsonify(results)
    except Exception as e:
        return jsonify([])

if __name__ == '__main__':
    app.run(debug=True, port=8080)
