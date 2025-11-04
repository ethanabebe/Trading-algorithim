#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Wrapper to safely import the trading algorithm without executing module-level code
"""

import sys
import types
import importlib.util
import matplotlib
matplotlib.use('Agg')  # Force non-interactive backend

def load_companydata():
    """Load only the companydata class without executing module-level code"""
    
    # Load the module source
    spec = importlib.util.spec_from_file_location("Tradingalgorithim3", "Tradingalgorithim3.py")
    module = importlib.util.module_from_spec(spec)
    
    # Read the file and remove problematic lines
    with open("Tradingalgorithim3.py", 'r') as f:
        source = f.read()
    
    # Find where the class ends and module-level code begins
    # We'll stop before line 762 where comparecompanies() is called
    lines = source.split('\n')
    safe_lines = lines[:761]  # Stop before line 762
    safe_source = '\n'.join(safe_lines)
    
    # Execute only the safe part
    exec(safe_source, module.__dict__)
    
    # Return the companydata class
    return module.companydata

# Load the class once
companydata = load_companydata()
