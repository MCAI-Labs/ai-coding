"""Independently verify the public ER-002 recorder output."""
import csv
import sys
from pathlib import Path

observed, reference = map(Path, sys.argv[1:])
assert observed.read_bytes() == reference.read_bytes(), "recorder and reference CSV differ"
with observed.open(newline="") as file:
    rows = list(csv.DictReader(file))
expected = [
    ("cold_window", 12, 4, 44, 12, "2A 2B 2C 2A 2B 2C 2A 2B 2C 2A 2B 2C"),
    ("cached_window", 8, 4, 24, 12, "2A 2B 2C 2B 2C 2A 2C 2C"),
]
assert len(rows) == len(expected)
for row, target in zip(rows, expected):
    values = tuple(int(row[key]) for key in ("command_calls", "ramwr_calls", "command_bytes", "pixel_bytes"))
    assert (row["mode"], *values, row["opcodes"]) == target
    assert row["opcodes"].split().count("2C") == int(row["ramwr_calls"])
    print(row["mode"], *values)
print("reference CSV matches")
