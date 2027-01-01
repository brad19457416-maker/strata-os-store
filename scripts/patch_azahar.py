#!/usr/bin/env python3
"""
Idempotent patcher for Azahar Android (AYN Thor Max / Strata Edition):
1. Adds `android:excludeFromRecents="true"` on EmulationActivity so Recents stays clean.
2. Suppresses the duplicate startup "Press Back to open menu" Toast on dual-screen launch.
3. Injects a minimal `ThorBridgePoller.kt` helper polling `http://127.0.0.1:47620/command`.
"""
import os
import re
import sys

def patch_manifest(root: str) -> None:
    manifest = os.path.join(root, "src", "android", "app", "src", "main", "AndroidManifest.xml")
    if not os.path.isfile(manifest):
        print(f"[warn] Manifest not found: {manifest}")
        return
    with open(manifest, "r", encoding="utf-8") as f:
        text = f.read()
    pattern = r'(<activity[^>]*EmulationActivity[^>]*)(>)'
    def repl(m):
        tag = m.group(1)
        if "excludeFromRecents" in tag:
            return m.group(0)
        return f'{tag}\n            android:excludeFromRecents="true"{m.group(2)}'
    new_text = re.sub(pattern, repl, text)
    if new_text != text:
        with open(manifest, "w", encoding="utf-8") as f:
            f.write(new_text)
        print("[ok] Patched EmulationActivity excludeFromRecents=true")

def strip_startup_toast(root: str) -> None:
    emu_dir = os.path.join(root, "src", "android", "app", "src", "main", "java")
    if not os.path.isdir(emu_dir):
        return
    for dirpath, _, files in os.walk(emu_dir):
        for fn in files:
            if fn != "EmulationActivity.kt":
                continue
            p = os.path.join(dirpath, fn)
            with open(p, "r", encoding="utf-8") as f:
                text = f.read()
            patched = re.sub(
                r'Toast\.makeText\([^\n]*menu[^\n]*\)\.show\(\)',
                '/* Strata patch: stripped duplicate startup menu toast */',
                text,
                flags=re.IGNORECASE,
            )
            if patched != text:
                with open(p, "w", encoding="utf-8") as f:
                    f.write(patched)
                print(f"[ok] Stripped startup toast in {p}")

def inject_thor_bridge(root: str) -> None:
    target_dir = os.path.join(root, "src", "android", "app", "src", "main", "java", "org", "citra", "citra_emu", "utils")
    os.makedirs(target_dir, exist_ok=True)
    out = os.path.join(target_dir, "ThorBridgePoller.kt")
    code = """package org.citra.citra_emu.utils

import java.net.HttpURLConnection
import java.net.URL
import kotlin.concurrent.thread

object ThorBridgePoller {
    @Volatile private var running = false

    fun start(onOpenMenu: () -> Unit) {
        if (running) return
        running = true
        thread(isDaemon = true, name = "StrataThorBridge") {
            while (running) {
                try {
                    val conn = URL("http://127.0.0.1:47620/command").openConnection() as HttpURLConnection
                    conn.connectTimeout = 400
                    conn.readTimeout = 400
                    val body = conn.inputStream.bufferedReader().use { it.readText() }
                    conn.disconnect()
                    if (body.contains("OPEN_MENU")) onOpenMenu()
                } catch (_: Throwable) {
                }
                Thread.sleep(500)
            }
        }
    }

    fun stop() { running = false }
}
"""
    with open(out, "w", encoding="utf-8") as f:
        f.write(code)
    print(f"[ok] Wrote {out}")

def main():
    root = sys.argv[1] if len(sys.argv) > 1 else "azahar"
    patch_manifest(root)
    strip_startup_toast(root)
    inject_thor_bridge(root)

if __name__ == "__main__":
    main()
