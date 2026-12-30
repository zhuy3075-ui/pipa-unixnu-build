#!/usr/bin/env bash
set -euo pipefail
root=$PWD
args=(-D "$root/device" --os macos-27 --out "$root/out")
cd unixnu-deps/UniXNU
case "$1" in
  configure)
    ./unixnu defconfig pipa_macos_defconfig "${args[@]}"
    ./unixnu status --json "${args[@]}" > "$root/status.json"
    jq -er '.output | select(endswith("/pipa/macos-27.3-26C5035r/pipa_macos"))' "$root/status.json"
    ;;
  sources)
    ./unixnu fetch "${args[@]}"
    ./unixnu ipsw fetch "${args[@]}"
    ./unixnu tree "${args[@]}"
    ;;
  kernel)
    ./unixnu build kernel "${args[@]}"
    kernel="$(jq -er '.output' "$root/status.json")/kernel/kernel.macho"
    test -s "$kernel"
    file "$kernel" | grep -i arm64
    shasum -a 256 "$kernel"
    ;;
  *) exit 2 ;;
esac
