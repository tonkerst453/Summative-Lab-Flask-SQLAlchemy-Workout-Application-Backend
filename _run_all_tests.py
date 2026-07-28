"""Run all tests and output results to a file in instance/ directory."""
import sys
import os

# Ensure we're in the right directory
os.chdir(os.path.dirname(os.path.abspath(__file__)))

# Create instance directory if it doesn't exist
os.makedirs('instance', exist_ok=True)

# Run pytest
import pytest

# Capture output
from io import StringIO
old_stdout = sys.stdout
sys.stdout = StringIO()

try:
    exit_code = pytest.main(['tests/', '-v', '--tb=long'])
    output = sys.stdout.getvalue()
finally:
    sys.stdout = old_stdout

# Write to file
with open('instance/test_results.txt', 'w', encoding='utf-8') as f:
    f.write(f"Exit code: {exit_code}\n\n")
    f.write(output)

# Also print to console
print(f"Exit code: {exit_code}")
print(output[:2000])
print("...(truncated)")
print(f"\nFull results written to instance/test_results.txt")

