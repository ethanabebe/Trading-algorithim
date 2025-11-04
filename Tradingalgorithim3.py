#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Sat Nov  1 15:48:55 2025

@author: ethanabebe
"""



#!/usr/bin/env python3
# -*- coding: utf-8 -*-

# =========================
# Imports
# =========================
import io
import json
import time
import numpy as np
import pandas as pd
import polars as pl
import requests
import certifi
import yfinance as yf
from sympy import symbols, Eq, solve
# If PyQt5 isn't installed, comment this next line out and let Matplotlib choose:
# matplotlib.use("Qt5Agg")
from mpl_toolkits.mplot3d import Axes3D  # noqa: F401 - needed to register 3D
import mplfinance as mpf
import math
from matplotlib.lines import Line2D 
import matplotlib
matplotlib.use("Qt5Agg")   # or "MacOSX" on mac, or "TkAgg"
import matplotlib.pyplot as plt
plt.ion()

# =========================
# Utilities
# =========================



# Example external CSV load (safe even if system certs are odd)
# data = read_csv_url("https://raw.githubusercontent.com/pycaret/pycaret/master/datasets/diamond.csv")


# =========================
# Core Class
# =========================
class companydata:
    # ---------- Data getters ----------
    @staticmethod
    def getdata(ticker: str, period: str = "4mo") -> pd.DataFrame:
        """Return a yfinance DataFrame (OHLCV) for the given period."""
        df = yf.Ticker(ticker).history(period=period)
        return df if not df.empty else pd.DataFrame()

    @staticmethod
    def findopen(ticker: str, period: str = "4mo") -> pd.Series:
        df = companydata.getdata(ticker, period=period)
        return df["Open"] if "Open" in df else pd.Series(dtype=float)

    @staticmethod
    def findclose(ticker: str, period: str = "1y") -> pd.Series:
        df = yf.Ticker(ticker).history(period=period)
        return df["Close"].dropna() if (not df.empty and "Close" in df) else pd.Series(dtype=float)

    # ---------- Simple stats / lines ----------
    @staticmethod
    def findaverage(ticker: str, period: str = "15mo") -> float:
        """Return simple slope between first and last open price divided by length."""
        open1 = companydata.findopen(ticker, period=period)
        if open1.empty or len(open1) < 2:
            return 0.0
        first, last = open1.iloc[0], open1.iloc[-1]
        slope = (last - first) / (len(open1) - 1)
        return float(slope)

    # ---------- Sharpe metrics ----------
    @staticmethod
    def sharpe_ratio(ticker: str, period: str = "1y", rf_annual: float = 0.04) -> float:
        """Annualized Sharpe ratio using simple daily returns."""
        close = companydata.findclose(ticker, period=period)
        if close.empty or len(close) < 3:
            return float("nan")
        ret = close.pct_change().dropna()
        rf_daily = rf_annual / 252.0
        ex = ret - rf_daily
        if ex.std(ddof=1) == 0 or not np.isfinite(ex.std(ddof=1)):
            return float("nan")
        return float((ex.mean() / ex.std(ddof=1)) * np.sqrt(252.0))

    @staticmethod
    def plotsharpeseries(ticker: str, period: str = "1y", rf_annual: float = 0.04):
        """Plot z-scored daily excess returns on a dark canvas and return (fig, ax)."""
        close = companydata.findclose(ticker, period=period)
        if close.empty or len(close) < 3:
            return None, None

        ret = close.pct_change().dropna()
        if ret.empty:
            return None, None

        rf_daily = rf_annual / 252.0
        ex = ret - rf_daily
        std = ex.std(ddof=1)
        if not np.isfinite(std) or std == 0:
            return None, None

        z = (ex / std).values

        fig, ax = plt.subplots(figsize=(12, 6))
        fig.patch.set_facecolor("black")
        ax.set_facecolor("black")

        ax.plot(z, linewidth=1.6, label="Excess returns (z-score)")
        ax.set_title(f"Sharpe line — {ticker}", color="white")
        ax.set_xlabel("Trading days", color="white")
        ax.set_ylabel("Z-score", color="white")
        ax.tick_params(colors="white")
        for sp in ax.spines.values():
            sp.set_visible(False)
        ax.grid(False)
        leg = ax.legend()
        for t in leg.get_texts():
            t.set_color("white")

        return fig, ax

        
        

    # ---------- Mean-reversion proxy ----------
    @staticmethod
    def reversiontomean_zscore(ticker: str, period: str = "15d") -> float:
        """Z-score of last close vs mean(close)."""
        close = companydata.findclose(ticker, period=period)
        if close.empty or len(close) < 2:
            return float("nan")
        sd = close.std(ddof=1)
        if not np.isfinite(sd) or sd == 0:
            return float("nan")
        return float((close.iloc[-1] - close.mean()) / sd)

    # ---------- Batch loop over a JSON list ----------
    @staticmethod
    def runloop(limit: int = 160, json_path: str = "company_tickers_exchange.json", period: str = "1y") -> np.ndarray:
        """
        Expects JSON like: {"data": [["...", "...", "TICKER"], ...]}
        Returns array [[name_or_ticker, zscore], ...]
        """
        try:
            with open(json_path, "r") as f:
                data = json.load(f).get("data", [])
        except Exception as e:
            print(f"Error reading {json_path}: {e}")
            return np.empty((0, 2), dtype=object)

        out = []
        for j, row in enumerate(data[:limit], start=1):
            try:
                name = row[2] if len(row) > 2 else "?"
                ticker = row[2] if len(row) > 2 else "?"
                val = companydata.calculateHurstratios(ticker)
            except Exception:
                name, val = (row[2] if len(row) > 2 else "?", float("nan"))
            out.append([name, val])
            # polite throttle
            time.sleep(0.03)
            if j % 200 == 0:
                time.sleep(1.0)

        return np.array(out, dtype=object)

    @staticmethod
    def stat_sig(threshold_abs: float = 2.0, **runloop_kwargs) -> np.ndarray:
        """Filter rows where |zscore| >= threshold."""
        arr = companydata.runloop(**runloop_kwargs)
        if arr.size == 0:
            return arr
        names = arr[:, 0]
        vals = arr[:, 1].astype(float)
        mask = np.isfinite(vals) & (np.abs(vals) >= threshold_abs)
        return np.column_stack([names[mask], vals[mask]])

    # ---------- Plotters ----------
    @staticmethod
    def plotcompanies(**stat_sig_kwargs):
        sig = companydata.stat_sig(**stat_sig_kwargs)
        if sig.size == 0:
            print("No significant companies to plot.")
            return
        names = sig[:, 0]
        for nm in names:
            series = companydata.findclose(nm)
            if series.empty:
                continue
            fig, ax = plt.subplots(figsize=(8, 6))
            ax.set_facecolor("black")
            ax.plot(series.values, label=nm)
            ax.set_xlabel("Number of days")
            ax.set_ylabel("Stock price")
            ax.set_title(f"STOCK PRICE OF {nm}")
            ax.grid(True, color="white", linewidth=.24, alpha=1)
            ax.legend()
            #plt.show(block=True)

    
 
    @staticmethod
    def plotcandlestick(
        ticker: str,
        period: str = "4mo",
        *,
        mav: tuple[int, ...] = (5, 10),
        volume: bool = True,          # kept for API compatibility but ignored to match style
        remove_frame: bool = False     # kept for API compatibility; frame is removed to match style
    ) -> None:
        """
        Plot a candlestick chart styled like plotcandlestickblack:
        - Black background everywhere
        - No volume pane
        - No grid or surrounding frame (spines removed)
        - Y axis on the right, white tick labels
        - Optional MAs (drawn atop price)
        """
        data = companydata.getdata(ticker, period=period)
        if data.empty:
            print(f"No data for {ticker}")
            return

        # Match first snippet's colors & style
        mc = mpf.make_marketcolors(
            up='green',
            down='red',
            edge='inherit',
            wick='inherit',
            volume='in'
        )
        s = mpf.make_mpf_style(
            marketcolors=mc,
            facecolor='black',
            figcolor='black',
            gridcolor='black',
            y_on_right=True
        )

        # Build a single-axis figure with black canvas
        fig, ax = plt.subplots(figsize=(7, 5), facecolor='black')
        fig.patch.set_facecolor('black')
        ax.set_facecolor('black')

        # No grid, no surrounding white box
        ax.grid(False)
        for spine in ax.spines.values():
            spine.set_visible(False)   # remove the frame entirely

        # Draw price candles (force volume off to match the first look)
        mpf.plot(
            data,
            type='candle',
            style=s,
            ax=ax,
            mav=mav if mav else None,
            volume=False,              # ignore `volume` param to mirror first function
            tight_layout=True,
            scale_padding=0,
            returnfig=True 
        )

        # White ticks/labels; x rotated 45°, y on the right (handled by style above)
        ymin, ymax = ax.get_ylim()
        ticks = np.linspace(ymin, ymax, 6)
        ax.set_yticks(ticks)
        ax.set_yticklabels([f"{t:.2f}" for t in ticks], color='white')
        ax.tick_params(axis='x', colors='white', labelrotation=45)
        ax.tick_params(axis='y', colors='white')

        # Title in white, minimal text
        ax.set_title(f"{ticker} Candlestick", color='white')

        






    @staticmethod
    def plotcandlestickblack(ticker: str, period: str):
        data = companydata.getdata(ticker, period=period)
        if data.empty:
            print(f"No data for {ticker}")
            return

        mc = mpf.make_marketcolors(
            up='green',
            down='red',
            edge='inherit',
            wick='inherit',
            volume='in'
        )
        s = mpf.make_mpf_style(
            marketcolors=mc,
            facecolor='black',
            figcolor='black',
            gridcolor='black',
            y_on_right=True
        )

        fig, ax = plt.subplots(figsize=(7, 5), facecolor='black')
        ax.set_facecolor('black')
        ax.grid(False)
        for spine in ax.spines.values():
            spine.set_color('none')

        mpf.plot(
            data,
            type='candle',
            style=s,
            ax=ax,
            volume=False,
            tight_layout=True,
            scale_padding=0
        )

        ymin, ymax = ax.get_ylim()
        ticks = np.linspace(ymin, ymax, 6)
        ax.set_yticks(ticks)
        ax.set_yticklabels([f"{tick:.2f}" for tick in ticks], color='white')
        ax.tick_params(axis='x', colors='white', labelrotation=45)
        ax.tick_params(axis='y', colors='white')

        fig.patch.set_facecolor('black')
        ax.set_title(f"{ticker} Candlestick", color='white')

    @staticmethod
    def calculatesharperatio(ticker):
        open1 = companydata.findopen(ticker)
        slope = companydata.findaverage(ticker)
        open1 = companydata.findopen(ticker)
        x = np.linspace(0, len(open1)-1, len(open1))   # from -10 to 10 with 200 points
        y = slope*x + open1.iloc[0]
        valuesEx = []
        for i in x: 
            valuesEx.append(slope*i+ open1.iloc[0])
        percentage_change = open1.pct_change().dropna()
        
        rf_annual = 0.04
        rf_daily = rf_annual / 252

        excess_returns = percentage_change - rf_daily
        re = excess_returns/ excess_returns.std()

        return re
    

        
    @staticmethod
    def plotperfor(ticker: str, period: str = "4mo"):
        """Plot the performance (closing price) of a ticker on a black background."""
        data = companydata.getdata(ticker, period=period)
        if data.empty:
            print(f"No data for {ticker}")
            return

        close_prices = data["Close"]
        dates = close_prices.index

        # --- Create dark figure ---
        fig, ax = plt.subplots(figsize=(7, 5), facecolor='black')
        ax.set_facecolor('black')
        ax.grid(False)
        # --- Plot performance line ---
        c = ""
        first = close_prices.iloc[0]
        last = close_prices.iloc[-1]
        c = "lime" if last > first else "red"
        ax.plot(dates, close_prices, color = c, linewidth=2, label=f'{ticker} Performance')
        for spine in ax.spines.values():
            spine.set_color('none')
        # --- Styling ---
        ax.set_title(f"{ticker} Performance over {period}", color= c, fontsize=14)
        ax.set_xlabel("Date", color='black')
        ax.set_ylabel("Price ($)", color='black')
        ax.tick_params(axis='x', colors='black', rotation=45)
        ax.tick_params(axis='y', colors='black')
        ax.grid(True, color='black', alpha=0.3)
        ax.legend(facecolor='black', edgecolor='black', labelcolor='black')

        plt.tight_layout()
        
    @staticmethod
    def checkHurstratio(ticker, numberofseries):
        
        data = companydata.findclose(ticker,"100d")
        data = np.array(data)
        '''val  = len(data)/numberofseries 
        val = val*len(data)'''
        val = 1/numberofseries
        
        val = val*(len(data))
        val1 = int((val))

        series = data[:val1]
        shortmean = np.mean(series)
        changedif = []
        for i in series: 
            changedif.append(i-shortmean)
        sum1 = 0 
        sumval = []
        for i in changedif: 
            sum1 = sum1 + i
            sumval.append((sum1))
       
        if len(sumval) ==0:
            return np.nan
        maxi = max(sumval)
        mini = min(sumval)
        r = maxi-mini
        std = np.std(series)
        if std == 0:
            return np.nan
        return ((r/std),val1)

    def calculateHurstratios(ticker):
        
        firstval,firstvalen = companydata.checkHurstratio(ticker,2)
        secval,secvallen = companydata.checkHurstratio(ticker,1)
        numerator = math.log(secval)-math.log(firstval)
        denominator = math.log(secvallen) - math.log(firstvalen)
        return (numerator/denominator)
        
       # s = (math.log(firstval)-math.log(secval))/(math.log(val) - math.log(len(getstockdata(ticker))))
        #return s
   
    @staticmethod
    def returnhalflife(ticker):
        
        data = companydata.findclose(ticker,"15d")
        change = np.diff(data)
        data = data[:-1]
        stockprice = companydata.findclose(ticker,"15d")
        meany = data.mean()
        meanchange= change.mean()
        ydeviation = data-meany
        devy = []
        changedev = change - meanchange
        product = ydeviation*changedev
        sumofproduct = sum(product)
        changedev = np.array(changedev)
        sd = np.std(changedev)
        denominator = []
       
        for i in ydeviation: 
            denominator.append(i**2)
       
        denominator = sum(denominator)
        lambdaval = (sumofproduct/denominator)
        return -(math.log(2))/lambdaval
 
    @staticmethod
    def plot_regression_with_next_day2(ticker: str, period: str = "15d"):
         """
         Regresses daily change (Δy) on level (y) over the given period:
             Δy_t = λ * y_t + c
         Then plots:
           - Actual close prices
           - In-sample predicted prices: y_t + (λ*y_t + c) for t = 0..n-2
           - Next-day predicted price at x = n (one step beyond the last known day)

         Returns
         -------
         float
             The next-day predicted close.
         """
         # --- Fetch data (expects a pandas Series) ---
         stockprice = companydata.findclose(ticker, period)
         if stockprice is None or len(stockprice) < 3:
             print(f"Not enough data for {ticker} ({period}). Need ≥ 3 points.")
             return float("nan")

         # Ensure numpy arrays (drop NaNs just in case)
         stockprice = stockprice.dropna()
         if len(stockprice) < 3:
             print(f"Not enough valid points after dropping NaNs for {ticker}.")
             return float("nan")

         # Levels y_t for t=0..n-2 (to align with Δy_t length)
         data = stockprice.values[:-1]                 # y_t (length n-1)
         change = np.diff(stockprice.values)           # Δy_t = y_{t+1} - y_t (length n-1)

         # Means
         meany = data.mean()
         meanchange = change.mean()

         # Deviations
         ydeviation = data - meany
         changedev = change - meanchange

         # Regression of Δy on y: λ = sum((y - mean y)(Δy - mean Δy)) / sum((y - mean y)^2)
         denom = np.sum(ydeviation ** 2)
         if denom == 0:
             print("Degenerate data (zero variance).")
             return float("nan")

         lambdaval = float(np.sum(ydeviation * changedev) / denom)
         constantval = float(meanchange - lambdaval * meany)

         # In-sample predicted prices for t = 0..n-2:
         # ŷ_{t+1} = y_t + (λ*y_t + c)
         predicted_price = data + (lambdaval * data + constantval)  # length n-1

         # Next-day prediction (one step beyond the last known point)
         last_y = stockprice.values[-1]                # y_{n-1}
         next_day_predicted = float(last_y + (lambdaval * last_y + constantval))

         # --- Plotting ---
         n = len(stockprice)
         x_actual = np.arange(n)                       # 0..n-1
         x_pred_in_sample = np.arange(n - 1)           # 0..n-2
         x_next = n                                    # plot next-day at x = n

         plt.figure(figsize=(8, 4))
         # Actual price series
         plt.plot(x_actual, stockprice.values, label="Actual Price")
         # In-sample predicted (ends at x = n-2 aligned to predicting y_{t+1})
         # To visually compare, we can shift it by +1 on x-axis if you prefer.
         # Here, keep as predictor-at-time-t drawn at x=t for clarity:
         plt.plot(x_pred_in_sample, predicted_price, label="Predicted (in-sample)")

         # Connect last actual to next-day prediction
         plt.plot([n - 1, x_next], [last_y, next_day_predicted], linestyle="--")

         # Next-day predicted point
         plt.scatter([x_next], [next_day_predicted], s=80, label="Next Day Prediction")

         plt.legend()
         plt.title(f"Regression Prediction line for  {ticker}")
         plt.xlabel("Number of Days (index)")
         plt.ylabel("Price")
         plt.grid(True)
         plt.tight_layout()
         

         print(f"{ticker} next-day predicted close: {next_day_predicted:.4f}")
         return next_day_predicted


    @staticmethod
    def plot_regression_with_next_day(ticker: str, period: str = "15d"):
        """
        One-step-ahead forecast using AR(1):
            y_{t+1} = a + b * y_t
        (This is algebraically equivalent to regressing Δy_t on y_t with intercept.)

        Plots:
          - Actual close prices y_0..y_{n-1}
          - In-sample predictions for y_{1..n-1}, plotted at x = 1..n-1
          - One-step-ahead forecast at x = n (beyond the last known day)

        Returns
        -------
        float
            Next-day predicted close (y_n).
        """
        # --- Get close series from your existing API ---
        # Expecting a pandas Series indexed by date or integer
        y_series = companydata.findclose(ticker, period)
        if y_series is None or len(y_series) < 3:
            print(f"Not enough data for {ticker} ({period}). Need ≥ 3 points.")
            return float("nan")

        y_series = y_series.dropna()
        if len(y_series) < 3:
            print(f"Not enough valid points after dropping NaNs for {ticker}.")
            return float("nan")

        y = y_series.values.astype(float)
        n = len(y)

        # Targets and regressors
        y_t   = y[:-1]      # 0..n-2
        y_tp1 = y[1:]       # 1..n-1

        # OLS with intercept: y_{t+1} = a + b * y_t
        X = np.column_stack([np.ones_like(y_t), y_t])
        beta, *_ = np.linalg.lstsq(X, y_tp1, rcond=None)
        a, b = map(float, beta)

        # In-sample predictions for y_{1..n-1}
        pred_in = a + b * y_t

        # One-step-ahead forecast from last observed y_{n-1}
        next_day_pred = float(a + b * y[-1])

        # Error metrics (in-sample next-day)
        resid = y_tp1 - pred_in
        mae  = float(np.mean(np.abs(resid)))
        mape = float(np.mean(np.abs(resid / np.maximum(1e-12, y_tp1))) * 100.0)
        # R^2
        ss_res = float(np.sum(resid**2))
        ss_tot = float(np.sum((y_tp1 - np.mean(y_tp1))**2))
        r2 = 1.0 - ss_res / ss_tot if ss_tot > 0 else float("nan")

        # --- Plotting (properly aligned) ---
        x_actual = np.arange(n)          # 0..n-1
        x_pred   = np.arange(1, n)       # 1..n-1 (predicting y_{t+1})

        fig, ax = plt.subplots(figsize=(9, 4.5))
        fig.patch.set_facecolor("black")   # figure background
        ax.set_facecolor("black")
        plt.plot(x_actual, y, label="Actual Price", linewidth=1.6)
        plt.plot(x_pred,   pred_in, label="Predicted (in-sample, t+1)", linewidth=1.6)

        



        # Next-day segment and point
        plt.plot([n-1, n], [y[-1], next_day_pred], linestyle="--", linewidth=1.2)
        plt.scatter([n], [next_day_pred], s=80, label="Next-Day Forecast")

        plt.title(f"{ticker} — AR(1) one-step forecast  |  a={a:.4f}, b={b:.4f}  |  "
                  f"MAE={mae:.4f}, MAPE={mape:.2f}%, R²={r2:.3f}")
        plt.xlabel("Index (days)")
        ax.tick_params(colors="white")
        ax.xaxis.label.set_color("white")
        ax.yaxis.label.set_color("white")
        ax.title.set_color("white")
        plt.ylabel("Close Price")
        plt.grid(True)
        plt.legend()
        plt.tight_layout()
        plt.show(block=True)

        print(f"{ticker} next-day predicted close: {next_day_pred:.4f}")
        print(f"a (intercept) = {a:.6f},  b (AR coef) = {b:.6f}")
        print(f"MAE = {mae:.6f},  MAPE = {mape:.3f}%,  R² = {r2:.4f}")
        return next_day_pred

    
    
    @staticmethod
    def reccomendcompany():
        
        #if Hurstratio >                       #H = 0.5 (randomwalk), H > 0.5 (trending series), H < 0.5 (mean-reverting ser)
        #z_score = companydata.reversiontomean_zscore(ticker,"15d")
        data1 = companydata.runloop()
        companies = []
        '''lambda1 = companydata.buildregressionline(ticker,"15d")[0]
        halflife = -(math.log(2))/(lambda1)'''
        for idx, i in enumerate(data1):  # assuming stocks is your list
            if i[1] < 0.5 and abs(companydata.reversiontomean_zscore(i[0])) >= 1:
                '''companydata.plotcandlestick(i[0], "40d")
                companydata.plotperfor(i[0], "4mo")
                companydata.plotcandlestickblack(i[0], "4mo")           
                companydata.plot_regression_with_next_day(i[0])
                companydata.calculatesharperatio(i[0])'''
                companies.append(i[0])
                plt.show(block=True)  # non-blocking show (idempotent)
                plt.pause(0.1)
                #plt.show(block=False)
            '''else:
                print("this company is shit bitch ass nigga: " + i[0])'''
        return companies
    @staticmethod
    def comparecompanies():
        #companies = companydata.reccomendcompany()
        companies = ["GS"]
        halflives = [companydata.returnhalflife(i) for i in companies]
        paired = list(zip(companies, halflives))
        best_company, best_halflife = min(paired, key=lambda x: x[1])
        companydata.plotcandlestick(best_company, "40d")
        companydata.plotperfor(best_company, "4mo")
        fig, ax = companydata.plotsharpeseries("AAPL")
        companydata.plotcandlestickblack(best_company, "4mo")           
        companydata.plot_regression_with_next_day(best_company)
        plt.show(block=False)  # non-blocking show (idempotent)
        plt.pause(0.1)

        prices = companydata.findclose(best_company,"15d")
        sd = float(prices.std())


        mean_value = companydata.findaverage(best_company,"15d")
        current_price = companydata.findclose(best_company,"15d")[:-1]
        expected_return = (mean_value - current_price) / current_price * 100
        halflife = companydata.returnhalflife(best_company)
        period = "15 days"
        sharpe = companydata.calculatesharperatio()
        stop_loss_level = current_price - (2*sd)
        print(f"""
              With an investment in {best_company}, you can expect an estimated {'upside' if expected_return > 0 else 'downside'} 
              of {abs(expected_return):.2f}% based on its recent mean-reversion behavior. 
              We estimate that this reversion to the mean will occur within approximately {halflife:.1f} trading days, 
              based on the calculated half-life of mean reversion.

              The company's intrinsic (mean) value over the past {period} is estimated at ${mean_value:.2f}, 
              while it currently trades at ${current_price:.2f}. 
              This suggests the stock is currently trading at a {abs((current_price - mean_value)/mean_value)*100:.2f}% 
              {'premium' if current_price > mean_value else 'discount'} to its average valuation.

              With an investment in this company, you take on the inherent risk of price volatility relative to its expected return, 
              as reflected by its Sharpe ratio — a measure of risk-adjusted performance. 
              The company has a Sharpe ratio of {sharpe:.2f}, indicating that for each unit of risk, 
              the stock historically delivered {sharpe:.2f} units of excess return above the risk-free rate.

              We reccomend setting a stop-loss near ${stop_loss_level:.2f}, which corresponds to roughly **two standard deviations **
              (${2*sd:.2f}) below the current price (${current_price:.2f}). This provides protection against rare but sever deviations 
              from the expected mean-reversion trajectory
              """)

    @staticmethod
    def summary():
        import numpy as np

        companies = companydata.reccomendcompany()
        halflives = [companydata.returnhalflife(i) for i in companies]
        # guard against NaN half-lives
        paired = [(c, hl if np.isfinite(hl) else float("inf")) for c, hl in zip(companies, halflives)]
        best_company, halflife = min(paired, key=lambda x: x[1])

        # --- Prices (15d window) ---
        prices = companydata.findclose(best_company, "15d")
        if prices is None or prices.empty:
            return f"No data found for {best_company}."

        current_price = float(prices.iloc[-1])
        mean_value    = float(prices.mean())
        sd            = float(prices.std(ddof=1))

        # --- Metrics (all scalars) ---
        expected_return = float((mean_value - current_price) / current_price * 100.0)
        sharpe = float(companydata.sharpe_ratio(best_company, period="15d"))  # numeric Sharpe
        stop_loss_level = float(current_price - 2.0 * sd)
        deviation_pct = float(abs((current_price - mean_value) / mean_value) * 100.0) if mean_value != 0 else float("nan")
        period = "15 days"

        direction = "upside" if expected_return > 0 else "downside"

        # --- Build and return the summary string (no internal print) ---
        return (
            f"\nWith an investment in {best_company}, you can expect an estimated {direction} of {abs(expected_return):.2f}% "
            f"based on its recent mean-reversion behavior. We estimate that this reversion to the mean will occur within "
            f"approximately {halflife:.1f} trading days, based on the calculated half-life of mean reversion.\n\n"
            f"The company's intrinsic (mean) value over the past {period} is estimated at ${mean_value:.2f}, "
            f"while it currently trades at ${current_price:.2f}. This suggests the stock is currently trading at a "
            f"{deviation_pct:.2f}% {'premium' if current_price > mean_value else 'discount'} to its average valuation.\n\n"
            f"With an investment in this company, you take on the inherent risk of price volatility relative to its expected return, "
            f"as reflected by its Sharpe ratio — a measure of risk-adjusted performance. The company has a Sharpe ratio of {sharpe:.2f}, "
            f"indicating that for each unit of risk, the stock historically delivered {sharpe:.2f} units of excess return above the risk-free rate.\n\n"
            f"We recommend setting a stop-loss near ${stop_loss_level:.2f}, which corresponds to roughly two standard deviations "
            f"(${2*sd:.2f}) below the current price (${current_price:.2f}). This provides protection against rare but severe deviations "
            f"from the expected mean-reversion trajectory.\n"
        )




companydata.comparecompanies()
# =========================
# EXAMPLES (uncomment to run)
# =========================
# companydata.plotcandlestickblack("AAPL")
# print("Sharpe:", companydata.sharpe_ratio("AAPL"))
# companydata.create3dgraph("AAPL", period="3mo")
# sig = companydata.stat_sig(limit=50, json_path="company_tickers_exchange.json", period="1y")
# print(sig)
