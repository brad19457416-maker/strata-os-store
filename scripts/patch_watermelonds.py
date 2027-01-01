#!/usr/bin/env python3
"""
Idempotent patcher for WatermelonDS / melonDS Android (AYN Thor Max / Strata Edition):
1. Adds `android:excludeFromRecents="true"` on EmulatorActivity so Recents only shows Strata.
"""
import os
import re
import sys

def patch_manifest(root: str) -> None:
    manifest = os.path.join(root, "app", "src", "main", "AndroidManifest.xml")
    if not os.path.isfile(manifest):
        print(f"[warn] Manifest not found: {manifest}")
        return
    with open(manifest, "r", encoding="utf-8") as f:
        text = f.read()
    pattern = r'(<activity[^>]*EmulatorActivity[^>]*)(>)'
    def repl(m):
        tag = m.group(1)
        if "excludeFromRecents" in tag:
            return m.group(0)
        return f'{tag}\n            android:excludeFromRecents="true"{m.group(2)}'
    new_text = re.sub(pattern, repl, text)
    if new_text != text:
        with open(manifest, "w", encoding="utf-8") as f:
            f.write(new_text)
        print("[ok] Patched EmulatorActivity excludeFromRecents=true")

def main():
    root = sys.argv[1] if len(sys.argv) > 1 else "watermelonds"
    patch_manifest(root)

if __name__ == "__main__":
    main()
