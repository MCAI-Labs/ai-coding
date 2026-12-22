"""Measure which evidence is visible in two public MoteFrame source packets."""
import subprocess
import sys
from pathlib import Path

root = Path(sys.argv[1])
display = Path("crates/moteframe-display")
test = "test_should_reuse_unchanged_axes_but_restart_ram_for_every_write"
facts = (
    "moteframe-display",
    "DcsDisplay::Color",
    "fn " + test + "()",
    "assert_eq!(\n        b.commands,",
)
base = [Path("README.md")]
expanded = base + [display / "README.md", display / "tests/stream.rs"]
for label, paths in (("root", base), ("expanded", expanded)):
    packet = "\n".join((root / path).read_text(encoding="utf-8") for path in paths)
    print(label, [int(fact in packet) for fact in facts])
subprocess.run(
    ["cargo", "test", "--offline", "--locked", "-p", "moteframe-display",
     "--test", "stream", test, "--", "--exact"],
    cwd=root, check=True,
)
