
import argparse
import re
import yaml
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument("--contract", required=True)
parser.add_argument("--migration", required=True)
args = parser.parse_args()

with open(args.contract, "r") as file:
    contract = yaml.safe_load(file)

columns = contract["columns"]

sql = Path(args.migration).read_text()

drops = re.findall(
    r"ALTER\s+TABLE\s+\w+\s+DROP\s+COLUMN\s+[`\"]?(\w+)",
    sql,
    re.IGNORECASE
)

violations = [col for col in drops if col in columns]

if violations:
    print("FAILED: Contract violation detected!")
    for col in violations:
        print(f"Forbidden column deletion: {col}")
    raise SystemExit(1)

print("PASSED: No contract violations detected.")
