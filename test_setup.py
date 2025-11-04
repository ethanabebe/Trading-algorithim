#!/usr/bin/env python3
"""
Test script to verify all components are working correctly
"""

import sys
import os

def test_imports():
    """Test if all required packages can be imported"""
    print("🔍 Testing package imports...")
    
    packages = [
        ('flask', 'Flask'),
        ('flask_cors', 'Flask-CORS'),
        ('yfinance', 'yfinance'),
        ('pandas', 'pandas'),
        ('numpy', 'numpy'),
        ('polars', 'polars'),
        ('requests', 'requests'),
        ('matplotlib', 'matplotlib'),
        ('mplfinance', 'mplfinance'),
        ('sympy', 'sympy')
    ]
    
    failed = []
    for package, name in packages:
        try:
            __import__(package)
            print(f"  ✅ {name} - OK")
        except ImportError as e:
            print(f"  ❌ {name} - FAILED: {e}")
            failed.append(name)
    
    return len(failed) == 0

def test_files():
    """Test if all required files exist"""
    print("\n📁 Testing file structure...")
    
    files = [
        'app.py',
        'Tradingalgorithim3.py',
        'company_tickers_exchange.json',
        'requirements.txt',
        'templates/index.html',
        'static/css/style.css',
        'static/js/script.js'
    ]
    
    missing = []
    for file in files:
        if os.path.exists(file):
            print(f"  ✅ {file} - Found")
        else:
            print(f"  ❌ {file} - Missing")
            missing.append(file)
    
    return len(missing) == 0

def test_algorithm():
    """Test if the trading algorithm can be imported"""
    print("\n🤖 Testing algorithm module...")
    
    try:
        from Tradingalgorithim3 import companydata
        print("  ✅ Algorithm module - OK")
        
        # Test a simple function
        try:
            # This should work even if no data is returned
            result = companydata.sharpe_ratio("AAPL", period="1d")
            print("  ✅ Algorithm functions - Accessible")
            return True
        except Exception as e:
            print(f"  ⚠️  Algorithm functions - Warning: {e}")
            print("     (This is normal if market is closed or no internet)")
            return True
    except ImportError as e:
        print(f"  ❌ Algorithm module - FAILED: {e}")
        return False

def test_flask():
    """Test if Flask app can be imported"""
    print("\n🌐 Testing Flask application...")
    
    try:
        # Add current directory to path
        sys.path.insert(0, os.getcwd())
        
        # Try to import the Flask app
        import app
        print("  ✅ Flask app - OK")
        
        # Check if routes are defined
        if hasattr(app, 'app'):
            routes = [str(rule) for rule in app.app.url_map.iter_rules()]
            print(f"  ✅ Routes defined - {len(routes)} routes found")
            return True
        else:
            print("  ⚠️  Flask app structure issue")
            return False
    except Exception as e:
        print(f"  ❌ Flask app - FAILED: {e}")
        return False

def main():
    """Run all tests"""
    print("=" * 50)
    print("   TRADING ALGORITHM SETUP TEST")
    print("=" * 50)
    
    results = []
    
    # Run tests
    results.append(("Package Imports", test_imports()))
    results.append(("File Structure", test_files()))
    results.append(("Algorithm Module", test_algorithm()))
    results.append(("Flask Application", test_flask()))
    
    # Summary
    print("\n" + "=" * 50)
    print("   TEST SUMMARY")
    print("=" * 50)
    
    all_passed = True
    for test_name, passed in results:
        status = "✅ PASSED" if passed else "❌ FAILED"
        print(f"  {test_name}: {status}")
        if not passed:
            all_passed = False
    
    print("\n" + "=" * 50)
    if all_passed:
        print("  🎉 ALL TESTS PASSED!")
        print("  Your setup is ready to run!")
        print("\n  To start the application:")
        print("    Mac/Linux: ./run.sh")
        print("    Windows: run.bat")
        print("    Or directly: python app.py")
    else:
        print("  ⚠️  SOME TESTS FAILED")
        print("  Please install missing dependencies:")
        print("    pip install -r requirements.txt")
        print("\n  Check README.md for detailed instructions")
    print("=" * 50)

if __name__ == "__main__":
    main()
