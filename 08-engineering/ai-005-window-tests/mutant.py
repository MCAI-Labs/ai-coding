"""Inject a display-only teaching fault in a disposable public source copy."""
import subprocess
import sys
from pathlib import Path

root = Path(sys.argv[1])
file = root / "crates/moteframe-display/src/lib.rs"
test = "test_should_reuse_unchanged_axes_but_restart_ram_for_every_write"
source = file.read_text(encoding="utf-8")
old = "self.bus.command(0x2c, &[])?;"
assert source.count(old) == 1, "upstream changed; inspect the RAMWR emission first"
command = ["cargo", "test", "--offline", "--locked", "-p", "moteframe-display",
           "--test", "stream", test, "--", "--exact"]
subprocess.run(command, cwd=root, check=True)
try:
    replacement = """if self.window != Some(rectangle) {
            self.bus.command(0x2c, &[])?;
        }"""
    file.write_text(source.replace(old, replacement), encoding="utf-8")
    result = subprocess.run(command, cwd=root, capture_output=True, text=True)
    print(result.stdout)
    assert result.returncode != 0 and "assertion `left == right` failed" in result.stdout
    assert "b.commands" in (root / "crates/moteframe-display/tests/stream.rs").read_text()
    print("baseline=pass mutant=failed_at_trace_assertion")
finally:
    file.write_text(source, encoding="utf-8")

subprocess.run(command, cwd=root, check=True)
