"""Rebase the device's directory list on the pinned upstream list, without losing libexec."""
from pathlib import Path

base = Path("unixnu-deps/UniXNU/profiles/os/macos-27.3-26C5035r/patches/xnu-12377/macos-addon-sbin.patch")
device = Path("device/patches/xnu-12377/14-macos-addon-daemons.patch")
src = base.read_text().splitlines()
target = device.read_text().splitlines()
start, = [n for n, line in enumerate(src) if line.startswith("+static void") and src[n+1].startswith("+native_owner_macos_addon_sbin(")]
context = [s[1:] for s in src[start:start+7]]
hunk, = [n for n, line in enumerate(target) if line.startswith("@@ ")]
old = [s[1:] for s in target[hunk+1:] if s.startswith((" ", "-"))]
new = [s[1:] for s in target[hunk+1:] if s.startswith("+")]
extra = '{"/private/var/ngpu/libexec", "/usr/libexec"}'
expected = [s.lstrip() for s in old]
expected[3] = expected[3].removesuffix("};") + ", " + extra + "};"
if expected != [s.lstrip() for s in context] or len(new) != 5 or "ngpu/daemons" not in new[3]:
    raise SystemExit("Unknown directory table or patch format")
new.insert(3, extra + ",")
added = ["+" + ("\t\t" if i in range(1,5) else "\t") + s.lstrip() for i,s in enumerate(new)]
result = target[:hunk] + [target[hunk].replace("+9798,11", "+9798,12")]
result += [" " + s for s in context[:3]] + ["-" + context[3]] + added + [" " + s for s in context[4:]]
device.write_text("\n".join(result) + "\n", encoding="utf-8", newline="\n")

# Upstream now names the same masked interrupt ID. Keep the current IRQ storm protection.
cpu = Path("unixnu-deps/UniXNU/drivers/ArmCpu/ArmCpu.cpp").read_text()
recipe = Path("device/scripts/build-pipa-armcpu.py")
script = recipe.read_text()
mask = "(id & 0xffffff)"
if cpu.count("const uint32_t intid = static_cast<uint32_t> " + mask + ";") != 1 or script.count(mask) != 4:
    raise SystemExit("Unrecognized IRQ mapping")
script = script.replace(mask, "intid")
if cpu.count("gSpiIpi && intid >= kIpiSpiBase && intid < kIpiSpiBase + ARMCPU_SMP_SLOTS") != 1:
    raise SystemExit("Unexpected ArmCpu SPI bounds")
recipe.write_text(script, encoding="utf-8", newline="\n")
