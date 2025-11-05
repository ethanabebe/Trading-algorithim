#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Wrapper to safely import the trading algorithm without executing module-level code
"""

import sys
import os
import types
import importlib.util

# Set matplotlib to non-interactive before any imports
import matplotlib
matplotlib.use('Agg')  # Force non-interactive backend
import matplotlib.pyplot as plt
plt.ioff()  # Turn off interactive mode

def load_companydata():
    """Load only the companydata class without executing module-level code"""
    
    # Suppress any print statements during import
    import io
    old_stdout = sys.stdout
    old_stderr = sys.stderr
    sys.stdout = io.StringIO()
    sys.stderr = io.StringIO()
    
    try:
        # Load the module source
        spec = importlib.util.spec_from_file_location("Tradingalgorithim3", "Tradingalgorithim3.py")
        module = importlib.util.module_from_spec(spec)
        
        # Read the file and remove problematic lines
        with open("Tradingalgorithim3.py", 'r') as f:
            source = f.read()
        
        # Find where the class ends and module-level code begins
        # We'll stop before line 761 where comparecompanies() is called
        lines = source.split('\n')
        safe_lines = lines[:760]  # Stop before line 761 (where comparecompanies() is called)
        safe_source = '\n'.join(safe_lines)
        
        # Execute only the safe part
        exec(safe_source, module.__dict__)
        
        return module.companydata
    finally:
        # Restore stdout/stderr
        sys.stdout = old_stdout
        sys.stderr = old_stderr

# Load the class once
companydata = load_companydata()
