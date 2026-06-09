import json
from pathlib import Path


def save_json_results(filepath: str, new_entry: dict):
    path = Path(filepath)

    # Load existing data if file exists
    if path.exists():
        with open(path, "r") as f:
            data = json.load(f)
    else:
        data = []

    # Append new experiment result
    data.append(new_entry)

    # Save back
    with open(path, "w") as f:
        json.dump(data, f, indent=2)
        