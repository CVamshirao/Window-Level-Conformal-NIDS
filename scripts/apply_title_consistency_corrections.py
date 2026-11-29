#!/usr/bin/env python3
"""
Script: apply_title_consistency_corrections.py
Author: Independent Verification Agent
Date: November 2026
Purpose: Perform dissertation-title consistency corrections across all project files.
Finalized Title:
"Window-Level Conformal Calibration of Per-Attack-Type False-Alarm Budgets for Flow-Based Network Intrusion Detection"
"""

import os
import sys
import json

FINAL_TITLE = "Window-Level Conformal Calibration of Per-Attack-Type False-Alarm Budgets for Flow-Based Network Intrusion Detection"

REPLACEMENTS = [
    # 1. Exact full old title strings and variants
    (
        "Design and Implementation of an AI-Based Real-Time Network Intrusion Detection and Monitoring System",
        FINAL_TITLE
    ),
    (
        "Design and Implementation of an AI-Based Real-Time Network Intrusion Detection System",
        FINAL_TITLE
    ),
    (
        "Multi-Class Flow-Based Network Intrusion Detection with Conformal Risk Control and Severity-Weighted Joint Calibration across Temporal and Cross-Environment Distribution Shift",
        FINAL_TITLE
    ),
    # 2. Document and Project header variants
    (
        "**Project:** M.Tech Dissertation — AI-Based Network Intrusion Detection System (AI-NIDS)",
        f"**Project:** M.Tech Dissertation — {FINAL_TITLE}"
    ),
    (
        "**Project:** AI-Based Network Intrusion Detection System (AI-NIDS) M.Tech Dissertation",
        f"**Project:** M.Tech Dissertation — {FINAL_TITLE}"
    ),
    (
        "**Dissertation Project:** AI-Based Network Intrusion Detection System (AI-NIDS)",
        f"**Dissertation Title:** {FINAL_TITLE}"
    ),
    (
        "**Dissertation Project: AI-Based Network Intrusion Detection System**",
        f"**Dissertation Title: {FINAL_TITLE}**"
    ),
    (
        "**Project:** M.Tech Dissertation — AI-Based Network Intrusion Detection System",
        f"**Project:** M.Tech Dissertation — {FINAL_TITLE}"
    ),
    (
        "## M.Tech Dissertation: Autonomous Network Intrusion Detection Benchmark",
        f"## M.Tech Dissertation: {FINAL_TITLE}"
    ),
    (
        "# Dissertation Project: Autonomous Network Intrusion Detection Benchmark",
        f"# Dissertation Title: {FINAL_TITLE}"
    ),
    (
        'title: "AI-NIDS: Multi-Dataset Flow-Based Network Intrusion Detection",',
        f'title: "{FINAL_TITLE}",'
    ),
]

EXCLUDE_DIRS = {'.git', '__pycache__', '.pytest_cache', 'venv', 'archive', 'node_modules', '.system_generated'}
EXCLUDE_EXTS = {'.pyc', '.joblib', '.pt', '.parquet', '.npy', '.zip', '.tar', '.gz', '.png', '.jpg', '.ico'}

def run_corrections(dry_run=True):
    change_log = []
    
    for root, dirs, files in os.walk('.'):
        # Prune excluded directories
        dirs[:] = [d for d in dirs if d not in EXCLUDE_DIRS]
        
        for f in files:
            ext = os.path.splitext(f)[1].lower()
            if ext in EXCLUDE_EXTS:
                continue
            
            filepath = os.path.normpath(os.path.join(root, f))
            # Skip this script itself
            if os.path.basename(filepath) == 'apply_title_consistency_corrections.py':
                continue
            
            try:
                with open(filepath, 'r', encoding='utf-8', errors='ignore') as fp:
                    content = fp.read()
            except Exception as e:
                print(f"Error reading {filepath}: {e}")
                continue
            
            modified = content
            file_changes = []
            
            for old_str, new_str in REPLACEMENTS:
                if old_str in modified:
                    count = modified.count(old_str)
                    file_changes.append({
                        "pattern": old_str,
                        "replacement": new_str,
                        "count": count
                    })
                    modified = modified.replace(old_str, new_str)
            
            if file_changes:
                change_log.append({
                    "file": filepath,
                    "changes": file_changes
                })
                if not dry_run:
                    with open(filepath, 'w', encoding='utf-8') as fp:
                        fp.write(modified)
    
    return change_log

if __name__ == '__main__':
    dry_run = '--execute' not in sys.argv
    mode_str = "DRY RUN" if dry_run else "EXECUTE"
    print(f"Starting title consistency correction in [{mode_str}] mode...")
    
    log = run_corrections(dry_run=dry_run)
    print(f"Processed. Total files to modify: {len(log)}")
    
    with open('title_correction_log.json', 'w', encoding='utf-8') as fp:
        json.dump(log, fp, indent=2)
    
    for entry in log:
        patterns = ", ".join([f"'{c['pattern'][:40]}...' ({c['count']}x)" for c in entry['changes']])
        print(f" - {entry['file']}: {patterns}")
