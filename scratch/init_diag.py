import os
import sys
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker

# Setup directories
diag_dir = 'deliverables/phase_2_combined/lightgbm_diagnostics'
fig_dir = 'results/figures/combined/lightgbm_diagnostics'
os.makedirs(diag_dir, exist_ok=True)
os.makedirs(fig_dir, exist_ok=True)

print("Directories initialized successfully.")

