#!/usr/bin/env python3
"""
Simple startup script for the web interface
"""

import os
import sys

# Set environment to avoid GUI issues
os.environ['MPLBACKEND'] = 'Agg'

# Run the Flask app directly
print("Starting Trading Algorithm Web Interface...")
print("=" * 50)
print("Server will be available at: http://localhost:8080")
print("Press Ctrl+C to stop")
print("=" * 50)

# Import and run the Flask app
try:
    import matplotlib
    matplotlib.use('Agg')
    
    # Import Flask app
    from app import app
    
    # Run the server
    app.run(debug=True, port=8080, use_reloader=False)
    
except KeyboardInterrupt:
    print("\nShutting down server...")
except Exception as e:
    print(f"Error starting server: {e}")
    print("\nTry running these commands manually:")
    print("  cd /Users/ethanabebe/Trading-algorithim")
    print("  source venv/bin/activate")
    print("  python -c 'from app import app; app.run(port=8080, use_reloader=False)'")
