# 🚀 Quick Start Guide - Trading Algorithm Dashboard

## 📋 5-Minute Setup

### Option 1: Automated Setup (Recommended)

#### Mac/Linux:
```bash
./run.sh
```

#### Windows:
```cmd
run.bat
```

The script will automatically:
- Create virtual environment
- Install all dependencies
- Start the web server
- Open at http://localhost:5001

---

### Option 2: Manual Setup

#### Step 1: Install Dependencies
```bash
pip3 install -r requirements.txt
```

#### Step 2: Run the Application
```bash
python3 app.py
```

#### Step 3: Open Browser
Navigate to: `http://localhost:5001`

---

## 🎯 Using the Dashboard

### 1. View Market Data
- Real-time indices (S&P 500, Dow, Nasdaq)
- Trending stocks ticker
- Latest financial news

### 2. Run the Algorithm
1. Click the green **"RUN ALGORITHM"** button
2. Wait ~15-30 seconds for analysis
3. View results:
   - Best stock recommendation
   - Predicted price movement
   - Risk metrics
   - Investment summary

### 3. Understanding Results
- **Green = Buy Signal**: Stock below mean, likely to rise
- **Metrics Explained**:
  - Sharpe Ratio: Risk-adjusted returns (higher = better)
  - Z-Score: Deviation from average (|2+| = strong signal)
  - Half-Life: Days until price normalizes

---

## 🔧 Troubleshooting

### "Module Not Found" Error
```bash
pip3 install -r requirements.txt
```

### Port Already in Use
Change port in `app.py` line 259:
```python
app.run(debug=True, port=5001)  # Try different port
```

### Algorithm Takes Too Long
Normal - analyzing multiple stocks (15-30 seconds typical)

### No Market Data
- Check internet connection
- Market may be closed (weekends/holidays)

---

## 💡 Tips

1. **Best Time to Run**: During market hours (9:30 AM - 4:00 PM EST)
2. **Refresh Data**: Algorithm updates every run
3. **Multiple Analyses**: Run several times for different market conditions

---

## 📊 What the Algorithm Does

1. **Scans** 100+ stocks for opportunities
2. **Analyzes** statistical patterns
3. **Identifies** mean-reverting stocks
4. **Calculates** optimal entry/exit points
5. **Recommends** best trading opportunity

---

## ⚡ Quick Commands Reference

| Action | Command |
|--------|---------|
| Run app | `python3 app.py` |
| Install deps | `pip3 install -r requirements.txt` |
| Test setup | `python3 test_setup.py` |
| Auto-start (Mac) | `./run.sh` |
| Auto-start (Win) | `run.bat` |

---

## 🆘 Need Help?

1. Run test: `python3 test_setup.py`
2. Check `README.md` for detailed docs
3. Verify all files exist in project folder

---

**Ready to trade smarter? Click RUN ALGORITHM! 🎯**
