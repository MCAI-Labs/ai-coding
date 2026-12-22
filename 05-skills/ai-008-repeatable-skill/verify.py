"""Use the existing mock suite to check the preview contract with no account access."""
import json
import subprocess
import sys
from pathlib import Path

skill = Path(__file__).resolve().parents[1] / "mcai-wechat" / "scripts"
sys.path.insert(0, str(skill))
from test_workflow import Cases  # noqa: E402

case = Cases("test_both_types_and_repeat")
case.setUp()
try:
    case.test_both_types_and_repeat()
    print(f"two first saves and two replays: add={case.api.calls['add']} upload={case.api.calls['upload']}")
    manifest = case.root / "news.json"
    spec = json.loads(manifest.read_text())
    del spec["source_url"]
    manifest.write_text(json.dumps(spec))
    out = case.root / "invalid.html"
    process = subprocess.run(
        [sys.executable, str(skill / "mcai_wechat.py"), "preview", str(manifest), "--out", str(out)],
        capture_output=True, text=True,
    )
    assert process.returncode == 1 and "'source_url'" in process.stderr and not out.exists()
    print(f"missing source_url: exit={process.returncode} preview_exists={out.exists()}")
finally:
    case.doCleanups()
