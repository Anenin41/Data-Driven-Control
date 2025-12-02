# Created: Tue 02 Dec 2025 @ 20:32:23 +0100
# Modified: Tue 02 Dec 2025 @ 20:37:58 +0100

from pathlib import Path
import sys
from itertools import combinations

import numpy as np
import pandas as pd

ORDER_COL = "order_id"


def load_order_ids(csv_path: Path) -> np.ndarray | None:
    """Load the order_id column from a CSV as a NumPy array of ints."""
    try:
        df = pd.read_csv(csv_path)
    except Exception as e:
        print(f"[ERROR] Could not read {csv_path}: {e}")
        return None

    if ORDER_COL not in df.columns:
        print(f"[ERROR] Column '{ORDER_COL}' not found in {csv_path}")
        return None

    # Drop NA just in case, and enforce int
    series = df[ORDER_COL].dropna()

    try:
        arr = series.astype(int).to_numpy()
    except ValueError as e:
        print(f"[ERROR] Cannot convert '{ORDER_COL}' to int in {csv_path}: {e}")
        return None

    return arr


def is_subsequence(short: np.ndarray, long: np.ndarray) -> bool:
    """
    Check if 'short' is a subsequence of 'long' (not necessarily contiguous),
    preserving order.
    """
    if len(short) == 0:
        return True
    if len(short) > len(long):
        return False

    i = 0  # index in short
    for val in long:
        if val == short[i]:
            i += 1
            if i == len(short):
                return True
    return False


def analyze_sets(order_id_arrays: dict[str, np.ndarray]) -> None:
    """Check if all files contain the same *set* of order_ids."""
    name_list = list(order_id_arrays.keys())
    set_list = [set(order_id_arrays[name]) for name in name_list]

    ref_set = set_list[0]
    all_same = all(s == ref_set for s in set_list[1:])

    if all_same:
        print("\n[SET CHECK] All files contain the same set of order_ids (ignoring order and duplicates).")
    else:
        print("\n[SET CHECK] Not all files share the same set of order_ids.")
        # Show some differences per file vs reference
        print(f"  Using '{name_list[0]}' as reference.")
        for name, s in zip(name_list[1:], set_list[1:]):
            missing_in_current = ref_set - s
            extra_in_current = s - ref_set
            print(f"  -> Compared to {name_list[0]} vs {name}:")
            print(f"     - order_ids missing in {name}: {len(missing_in_current)}")
            print(f"     - extra order_ids in {name}:  {len(extra_in_current)}")
            # show small sample
            if missing_in_current:
                print(f"       * Example missing: {sorted(list(missing_in_current))[:10]}")
            if extra_in_current:
                print(f"       * Example extra:   {sorted(list(extra_in_current))[:10]}")


def analyze_pairs(order_id_arrays: dict[str, np.ndarray]) -> None:
    """Pairwise pattern checks between files."""
    print("\n[PAIRWISE PATTERN CHECKS]")
    for (name_a, arr_a), (name_b, arr_b) in combinations(order_id_arrays.items(), 2):
        print("-" * 80)
        print(f"Comparing: {name_a}  <->  {name_b}")
        print(f"  Lengths: {len(arr_a)} vs {len(arr_b)}")

        # Subsequence checks (order-preserving)
        a_in_b = is_subsequence(arr_a, arr_b)
        b_in_a = is_subsequence(arr_b, arr_a)

        print(f"  Is sequence from {name_a} a subsequence of {name_b}? {'YES' if a_in_b else 'NO'}")
        print(f"  Is sequence from {name_b} a subsequence of {name_a}? {'YES' if b_in_a else 'NO'}")

        # Set differences
        set_a = set(arr_a)
        set_b = set(arr_b)

        only_in_a = set_a - set_b
        only_in_b = set_b - set_a

        print(f"  Unique order_ids only in {name_a}: {len(only_in_a)}")
        if only_in_a:
            print(f"    Example: {sorted(list(only_in_a))[:10]}")

        print(f"  Unique order_ids only in {name_b}: {len(only_in_b)}")
        if only_in_b:
            print(f"    Example: {sorted(list(only_in_b))[:10]}")


def main():
    # Data directory: ../data relative to this script
    script_dir = Path(__file__).resolve().parent
    data_dir = script_dir.parent / "data"

    if not data_dir.exists():
        print(f"[ERROR] Data directory does not exist: {data_dir}")
        sys.exit(1)

    csv_files = sorted(data_dir.glob("*.csv"))
    if not csv_files:
        print(f"[INFO] No .csv files found in {data_dir}")
        sys.exit(0)

    print(f"[INFO] Found {len(csv_files)} CSV file(s) in {data_dir}:")
    for f in csv_files:
        print(f"  - {f.name}")

    # Load all order_id arrays
    order_id_arrays: dict[str, np.ndarray] = {}
    for csv_path in csv_files:
        arr = load_order_ids(csv_path)
        if arr is None:
            print(f"[WARN] Skipping file due to previous errors: {csv_path.name}")
            continue
        order_id_arrays[csv_path.name] = arr
        print(f"[INFO] Loaded {len(arr)} order_id values from {csv_path.name}")

    if len(order_id_arrays) < 2:
        print("[INFO] Need at least 2 valid files to compare.")
        sys.exit(0)

    # Global set-level comparison
    analyze_sets(order_id_arrays)

    # Pairwise “pattern” comparisons (subsequence + set diffs)
    analyze_pairs(order_id_arrays)


if __name__ == "__main__":
    main()
