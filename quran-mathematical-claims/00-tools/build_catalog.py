"""Collect computed rows from the numbered audits into one TSV."""

import csv
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STATUSES = {"Matches", "Differs", "Comparison"}


def table_rows(path):
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("| "):
            yield [cell.strip() for cell in line[1:-1].split("|")]


def claim_rows(folder):
    if folder.name == "01-land-and-sea":
        path = folder / "results" / "summary.md"
        for label, land, sea, _, _, _ in list(table_rows(path))[1:]:
            target = ("13:32" if "Definite singular al-barr and al-baḥr" in label
                      or "restricted to the land sense" in label
                      or label.startswith("Land sense plus yabasan") else "")
            observed = f"{land}:{sea}"
            status = ("Matches" if observed == target else "Differs") if target else "Comparison"
            yield path, label, target, observed, status
        return

    path = folder / "results.md"
    for label, target, observed, status in list(table_rows(path))[1:]:
        if status not in STATUSES:
            raise ValueError(f"Unrecognized outcome {status!r} in {path}")
        yield path, label, "" if target == "—" else target, observed, status


def main():
    folders = sorted(path.parent for path in ROOT.glob("[0-9][0-9]-*/verify.py"))
    ids = [int(folder.name[:2]) for folder in folders]
    if not ids or ids != list(range(1, len(ids) + 1)):
        raise ValueError("Expected contiguous claim folder numbers from 01")

    counts = Counter()
    with (ROOT / "catalog.tsv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
        writer.writerow(("id", "folder", "rule", "expected", "observed", "outcome", "note", "report"))
        for folder in folders:
            rows = list(claim_rows(folder))
            if not rows:
                raise ValueError(f"No measurements in {folder}")
            for report, label, target, observed, status in rows:
                writer.writerow((folder.name[:2], folder.name, label, target, observed, status,
                                 f"{folder.name}/README.md", report.relative_to(ROOT)))
                counts[status] += 1
    print(f"Cataloged {sum(counts.values())} rows across {len(folders)} topics.")
    for name in ("Matches", "Differs", "Comparison"):
        print(f"{name}: {counts[name]}")


if __name__ == "__main__":
    main()
