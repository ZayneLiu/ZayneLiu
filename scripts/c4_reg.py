import re
import sys
from pathlib import Path

PATTERN = re.compile(
    bytes.fromhex(
        "5c5b536f6674776172655c5c5c5c436f6465576561766572735c5c5c5c43726f73734f7665725c5c5c5c63786f66666963655c5d"
    )
)


def preview(b: bytes) -> str:
    """Decode for display only — never used for writing."""
    try:
        return b.decode("utf-8").rstrip()
    except UnicodeDecodeError:
        return b.decode("utf-8", errors="backslashreplace").rstrip()


def block_end(lines, n):
    """Exclusive end index: hit line -> next empty line, including the empty line."""
    for k in range(n + 1, len(lines)):
        if lines[k].strip() == b"":  # empty or whitespace-only
            return k + 1  # include that empty line
    return len(lines)  # no empty line found -> through EOF


def main():
    path = Path(sys.argv[1])
    data = path.read_bytes()
    lines = data.splitlines(keepends=True)

    hits = [i for i, ln in enumerate(lines) if PATTERN.search(ln)]
    if not hits:
        print("No matches.")
        return

    ranges = []
    for n in hits:
        end = block_end(lines, n)

        # A previous accepted block may already cover this hit.
        if any(s <= n < e for s, e in ranges):
            print(f"\n(line {n + 1} is already inside a marked block — skipped)")
            continue

        print(f"\n--- match at line {n + 1}, block ends at line {end} ---")
        for j in range(n, end):
            print(f"{j + 1:>6}: {preview(lines[j])}")

        if input(f"Delete lines {n + 1}-{end}? [y/N] ").strip().lower() == "y":
            ranges.append((n, end))

    if not ranges:
        return

    ranges.sort()
    merged = []
    for start, end in ranges:
        if merged and start <= merged[-1][1]:
            merged[-1] = (merged[-1][0], max(end, merged[-1][1]))
        else:
            merged.append((start, end))

    for start, end in reversed(merged):
        del lines[start:end]

    path.write_bytes(b"".join(lines))
    print(f"Deleted {sum(e - s for s, e in merged)} line(s).")


if __name__ == "__main__":
    main()
