# Inspect File #
# Created: Tue 02 Dec 2025 @ 20:19:27 +0100
# Modified: Tue 02 Dec 2025 @ 20:26:07 +0100

# Packages
from pathlib import Path
import sys

import pandas as pd

def summarize_csv(path: Path, n_head: int = 5) -> None:
    """Load a CSV file with pandas and print useful info."""
    print("=" * 80)
    print(f"File: {path}")
    if not path.exists():
        print("  [ERROR] File does not exist.")
        return

    try:
        df = pd.read_csv(path)
    except Exception as e:
        print(f"  [ERROR] Could not read CSV: {e}")
        return

    # Basic shape
    n_rows, n_cols = df.shape
    print(f"  Shape: {n_rows} rows x {n_cols} columns")

    # Column names
    print("  Columns:")
    for col in df.columns:
        print(f"    - {col}")

    # Data types
    print("\n  Dtypes:")
    for col, dtype in df.dtypes.items():
        print(f"    {col}: {dtype}")

    # Missing values per column
    missing = df.isna().sum()
    if missing.sum() > 0:
        print("\n  Missing values per column:")
        for col, cnt in missing.items():
            print(f"    {col}: {cnt}")
    else:
        print("\n  Missing values per column: none")

    # Memory usage
    mem_bytes = df.memory_usage(deep=True).sum()
    mem_mb = mem_bytes / (1024 ** 2)
    print(f"\n  Approx. memory usage in pandas: {mem_mb:.2f} MB")

    # Preview first rows
    if n_head > 0:
        print(f"\n  Head (first {n_head} rows):")
        print(df.head(n_head))

    print("=" * 80)
    print()  # blank line between files


def main():
    # Default number of head rows to print
    n_head = 5

    # Allow optional override: python script.py 10  (shows 10 head rows)
    # or: python script.py 0 (skip head)
    if len(sys.argv) >= 2:
        try:
            n_head = int(sys.argv[1])
        except ValueError:
            print(f"[WARN] Invalid head value '{sys.argv[1]}', using default {n_head}.")

    # Data directory: ../data relative to this script
    script_dir = Path(__file__).resolve().parent
    data_dir = script_dir.parent / "data"

    if not data_dir.exists():
        print(f"[ERROR] Data directory does not exist: {data_dir}")
        return

    csv_files = sorted(data_dir.glob("*.csv"))

    if not csv_files:
        print(f"[INFO] No .csv files found in {data_dir}")
        return

    print(f"[INFO] Found {len(csv_files)} CSV file(s) in {data_dir}")
    for csv_path in csv_files:
        summarize_csv(csv_path, n_head=n_head)


if __name__ == "__main__":
    main()

