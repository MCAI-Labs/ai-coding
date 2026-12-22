"""Local example of the handler behind a read-only source lookup tool."""
import json
import subprocess
import sys
from pathlib import Path

PIN = "492b937d2210599caca4ff0671f00da1b052484f"
CATALOG = (
    "crates/moteframe-display/README.md",
    "crates/moteframe-display/tests/stream.rs",
    "crates/moteframe-ui/README.md",
)


def lookup(root, revision, name, first, last):
    if revision != PIN or not 1 <= first <= last or last - first >= 20:
        return {"status": "invalid_request"}
    matches = [path for path in CATALOG if name in (path, Path(path).name)]
    if not matches:
        return {"status": "not_found"}
    if len(matches) > 1:
        return {"status": "ambiguous", "candidates": matches}
    path = matches[0]
    data = subprocess.check_output(["git", "-C", str(root), "show", f"{revision}:{path}"], text=True)
    lines = data.splitlines()
    if last > len(lines):
        return {"status": "range_out_of_bounds", "line_count": len(lines)}
    return {"status": "found", "revision": revision, "path": path,
            "first": first, "last": last, "lines": lines[first - 1:last]}


if __name__ == "__main__":
    root = Path(sys.argv[1])
    cases = [
        ("stream.rs", 173, 175, "found"),
        ("does-not-exist.rs", 1, 1, "not_found"),
        ("README.md", 1, 1, "ambiguous"),
        ("stream.rs", 9999, 9999, "range_out_of_bounds"),
    ]
    for name, first, last, expected in cases:
        result = lookup(root, PIN, name, first, last)
        assert result["status"] == expected, result
        if expected == "found":
            assert result["lines"][1] == "fn test_should_reuse_unchanged_axes_but_restart_ram_for_every_write() {"
        print(json.dumps(result, ensure_ascii=False))
