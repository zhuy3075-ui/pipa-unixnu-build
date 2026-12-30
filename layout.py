"""Set the build sandbox's reference window. Never read or write a block device."""
import json
import re
import subprocess
import sys
import tomllib
from pathlib import Path

device = Path(sys.argv[1]).resolve()
board = device / "board.toml"
text = board.read_text(encoding="utf-8")
config = tomllib.loads(text)
if config["board"]["name"] != "pipa" or config["board"]["soc"] != "SM8250":
    sys.exit("Unexpected board")
plan = json.loads(subprocess.check_output([
    sys.executable, str(device / "scripts/setup-multiboot.py"), "--storage", "256gb",
    "--preset", "macos-80gb", "--unixnu-os", "macos-27", "--dry-run", "--json",
]))
android, mac = plan["partitions"]
start, end = mac["first_lba"], mac["last_lba"]
if not (plan["lba_bytes"] == config["userdata"]["lba_bytes"] == 4096
        and android["label"] == "userdata" and mac["label"] == "unixnu"
        and android["first_lba"] == plan["region_first_lba"] == 0x293000
        and android["last_lba"] + 1 == start == 0x2703700
        and end == 0x3b036ff and end <= plan["region_last_lba"]
        and (end - start + 1) * 4096 == 80 * 1024**3):
    sys.exit("Layout mismatch")
for key, value in (("first_lba", start), ("last_lba", end)):
    text, n = re.subn(rf"^{key} = 0x[0-9a-fA-F]+$", f"{key} = {value:#x}", text, flags=re.M)
    if n != 1:
        sys.exit(f"Unexpected {key} count")
    config["userdata"][key] = value
if tomllib.loads(text) != config:
    sys.exit("Unexpected board configuration changes")
board.write_text(text, encoding="utf-8")
print("Reference only: 256 GB / 80 GiB unixnu. No physical GPT checked.")
