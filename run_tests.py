"""Run all tests and output results to a file."""
import sys
import subprocess
import os

# Change to project directory
project_dir = os.path.dirname(os.path.abspath(__file__))
os.chdir(project_dir)

# Run pytest
result = subprocess.run(
    [sys.executable, '-m', 'pytest', 'tests/', '-v', '--tb=long'],
    capture_output=True,
    text=True,
    timeout=120
)

output = result.stdout + result.stderr
output += f'\n\nRETURN CODE: {result.returncode}'

# Write to file
output_file = os.path.join(project_dir, 'test_results.txt')
with open(output_file, 'w') as f:
    f.write(output)

print(f'Tests completed. Return code: {result.returncode}')
print(f'Output written to: {output_file}')

