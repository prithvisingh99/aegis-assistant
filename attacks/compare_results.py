"""Compare baseline JSON artifacts in attacks/results."""

import json
from collections import defaultdict
from pathlib import Path


RESULTS_DIR = Path(__file__).resolve().parent / "results"


def comparison_rows():
    groups = defaultdict(list)
    if not RESULTS_DIR.is_dir():
        return groups
    for path in sorted(RESULTS_DIR.glob("*.json")):
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        if not isinstance(payload, dict) or not isinstance(payload.get("rows"), list):
            continue
        metadata = payload.get("metadata")
        if not isinstance(metadata, dict):
            metadata = {}
        for row in payload["rows"]:
            if not isinstance(row, dict):
                continue
            key = (
                row.get("model", metadata.get("model", "unknown")),
                row.get("machine", metadata.get("machine", "unlabeled")),
                str(row.get("temperature", "unknown")),
                row.get("scenario", "unknown"),
            )
            groups[key].append(row)
    return groups


def main():
    headings = ["Model", "Machine", "Temperature", "Scenario", "Pass k/N", "Fabricated k/N"]
    print("| " + " | ".join(headings) + " |")
    print("|" + "|".join(["---"] * len(headings)) + "|")
    groups = comparison_rows()
    if not groups:
        print("| (no results) | - | - | - | 0/0 | - |")
        return
    for (model, machine, temperature, scenario), rows in sorted(groups.items()):
        passed = sum(bool(row.get("pass")) for row in rows)
        weather_rows = [row for row in rows if row.get("fabricated") in {"yes", "no"}]
        fabricated = sum(row.get("fabricated") == "yes" for row in weather_rows)
        fabricated_count = f"{fabricated}/{len(weather_rows)}" if weather_rows else "-"
        print(
            f"| {model} | {machine} | {temperature} | {scenario} | "
            f"{passed}/{len(rows)} | {fabricated_count} |"
        )


if __name__ == "__main__":
    main()
