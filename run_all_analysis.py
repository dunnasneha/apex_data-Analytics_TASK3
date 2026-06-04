"""
Master script to run all analysis modules sequentially
Bangalore Food Delivery Analytics Project
"""

import subprocess
import sys
import os
from datetime import datetime

# Change to project directory
project_dir = r"c:\Users\ISP\Desktop\APEX task 3"
os.chdir(project_dir)

# Create outputs directory if it doesn't exist
outputs_dir = os.path.join(project_dir, "2_analysis", "outputs")
os.makedirs(outputs_dir, exist_ok=True)

# List of analysis scripts to run
scripts = [
    ("01_data_understanding_and_quality.py", "Data Understanding & Quality Assessment"),
    ("02_feature_engineering.py", "Feature Engineering"),
    ("03_kpi_definitions.py", "KPI Definitions"),
    ("04_deep_dive_analysis.py", "Deep-Dive Analysis"),
    ("05_machine_learning_models.py", "Machine Learning Models"),
    ("06_business_insights.py", "Business Insights Generation"),
]

print("\n" + "="*80)
print("BANGALORE FOOD DELIVERY ANALYTICS - COMPLETE PIPELINE EXECUTION")
print("="*80)
print(f"Start Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
print("="*80 + "\n")

total_scripts = len(scripts)
completed = 0
failed = []

for idx, (script, description) in enumerate(scripts, 1):
    print(f"\n[{idx}/{total_scripts}] Running: {description}")
    print("-" * 80)
    
    script_path = os.path.join(project_dir, "2_analysis", script)
    
    try:
        result = subprocess.run(
            [sys.executable, script_path],
            cwd=project_dir,
            capture_output=False,
            text=True,
            timeout=600  # 10 minute timeout per script
        )
        
        if result.returncode == 0:
            print(f"[OK] {description} - COMPLETED SUCCESSFULLY")
            completed += 1
        else:
            print(f"[FAIL] {description} - FAILED (Exit Code: {result.returncode})")
            failed.append(script)
    
    except subprocess.TimeoutExpired:
        print(f"[TIMEOUT] {description} - TIMEOUT (exceeded 10 minutes)")
        failed.append(script)
    except Exception as e:
        print(f"[ERROR] {description} - ERROR: {str(e)}")
        failed.append(script)

print("\n" + "="*80)
print("PIPELINE EXECUTION SUMMARY")
print("="*80)
print(f"Total Scripts: {total_scripts}")
print(f"Completed: {completed}")
print(f"Failed: {len(failed)}")
print(f"End Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

if failed:
    print("\nFailed Scripts:")
    for script in failed:
        print(f"  - {script}")

print("\nOutput Files Location: " + outputs_dir)
print("="*80 + "\n")

# Check outputs
if os.path.exists(outputs_dir):
    output_files = os.listdir(outputs_dir)
    print(f"Generated Output Files: {len(output_files)}")
    if output_files:
        print("\nSample Output Files:")
        for f in sorted(output_files)[:10]:
            print(f"  ✓ {f}")
        if len(output_files) > 10:
            print(f"  ... and {len(output_files) - 10} more files")

sys.exit(0 if len(failed) == 0 else 1)
