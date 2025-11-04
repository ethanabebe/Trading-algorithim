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
    """Run the main trading algorithm"""
    try:
        # Set matplotlib to non-interactive mode for this request
        import matplotlib
        matplotlib.use('Agg')
        import matplotlib.pyplot as plt
        plt.ioff()
        
        # Get recommended companies
        print("Starting algorithm...")
        
        # Run the comparison which includes finding the best company
        companies = ["GS", "JPM", "MS", "BAC", "C"]  # Default financial companies
        halflives = []
        for company in companies:
            try:
                hl = companydata.returnhalflife(company)
                halflives.append(hl if np.isfinite(hl) else float('inf'))
            except:
                halflives.append(float('inf'))
        
        paired = list(zip(companies, halflives))
        best_company, best_halflife = min(paired, key=lambda x: x[1])
        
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
        
        # Generate summary
        summary = companydata.summary()
        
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
                'summary': summary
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
