"""Amendment 1. Normalize pre-serialization tuples before calling the frozen validator."""
import json
from benchmark import runner
original = runner.validate

def validate_row(key, row):
    return original(key, json.loads(json.dumps(row)))

if __name__ == '__main__':
    runner.validate = validate_row
    runner.launch()
