"""Compile the exact public topic and filter functions, with no service or network."""
import subprocess
import sys
import tempfile
from pathlib import Path

PIN = "76953bc4342d74faf73415010164ef3747ddb71d"


def extract(source, name):
    code = source.read_text(encoding="utf-8")
    start = code.index(f"pub fn {name}(")
    end = code.index("\n}", start) + 2
    return code[start:end], code.count("\n", 0, start) + 1, code.count("\n", 0, end) + 1


root = Path(sys.argv[1])
head = subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"], text=True).strip()
assert head == PIN, "check out the pinned public source first"
sources = [
    ("crates/mqtt-protocol/src/lib.rs", "valid_topic_name"),
    ("crates/mqtt-auth/src/lib.rs", "valid_filter"),
]
functions = []
for path, name in sources:
    code, lo, hi = extract(root / path, name)
    functions.append(code)
    print(f"{name} {path}:{lo}-{hi}")
test = r'''
fn main() {
    let cases = [
        ("sensor/room1/temp", true, true),
        ("sensor/+/temp", false, true),
        ("sensor/#/temp", false, false),
        ("sensor/#", false, true),
        ("", false, false),
    ];
    for (input, topic, filter) in cases {
        let got = (valid_topic_name(input), valid_filter(input));
        assert_eq!(got, (topic, filter), "{input:?}");
        println!("{input:?} topic={} filter={}", got.0, got.1);
    }
}
'''
with tempfile.TemporaryDirectory(prefix="ai-004-") as tmp:
    program = Path(tmp) / "check.rs"
    program.write_text("\n\n".join(functions) + test)
    binary = Path(tmp) / "check"
    subprocess.run(["rustc", "--edition=2021", str(program), "-o", str(binary)], check=True)
    subprocess.run([str(binary)], check=True)
