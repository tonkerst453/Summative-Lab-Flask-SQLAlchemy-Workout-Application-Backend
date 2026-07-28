"""Run pytest and capture results."""
import sys
import os

# Redirect output to a file
sys.stdout = open(os.path.join(os.path.dirname(__file__), 'pytest_results.txt'), 'w', encoding='utf-8')
sys.stderr = sys.stdout

os.chdir(os.path.dirname(os.path.abspath(__file__)))

import pytest
exit_code = pytest.main(['tests/', '-v', '--tb=long'])
print(f"\nExit code: {exit_code}")
sys.stdout.close()

