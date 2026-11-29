"""c4_plist.py FILE KEY — set plist date field KEY to (now - 24h)."""

import os
import plistlib
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

# path, key = sys.argv[1], sys.argv[2]
path, key = sys.argv[1], bytes.fromhex("466972737452756e44617465").decode()

# print(os.path.islink(path))

with open(Path(path).resolve(), "rb") as f:
    raw = f.read()
    fmt = plistlib.FMT_BINARY if raw.startswith(b"bplist") else plistlib.FMT_XML
    data = plistlib.loads(raw)


tmp = datetime.now(timezone.utc).replace(tzinfo=None) - timedelta(hours=24)
new_date = datetime(tmp.year, tmp.month, tmp.day, tmp.hour, tmp.minute, tmp.second)

print("Current: ", data[key])
print("New: ", new_date)

if input("Update? [y/N] ").strip().lower() == "y":
    data[key] = new_date

    with open(path, "wb") as f:
        plistlib.dump(data, f, fmt=fmt)
else:
    print("Cancelled")
