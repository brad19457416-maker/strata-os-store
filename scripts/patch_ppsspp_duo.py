#!/usr/bin/env python3
"""
Idempotent patcher for PPSSPP-Duo Android (AYN Thor Max / Strata Edition):
1. Adds `android:excludeFromRecents="true"` on PpssppActivity.
2. Injects `ThorBridgeClient.java` for `127.0.0.1:47620` telemetry + OPEN_MENU command polling.
"""
import os
import re
import sys

def patch_manifest(root: str) -> None:
    manifest = os.path.join(root, "android", "AndroidManifest.xml")
    if not os.path.isfile(manifest):
        print(f"[warn] Manifest not found: {manifest}")
        return
    with open(manifest, "r", encoding="utf-8") as f:
        text = f.read()
    pattern = r'(<activity[^>]*PpssppActivity[^>]*)(>)'
    def repl(m):
        tag = m.group(1)
        if "excludeFromRecents" in tag:
            return m.group(0)
        return f'{tag}\n            android:excludeFromRecents="true"{m.group(2)}'
    new_text = re.sub(pattern, repl, text)
    if new_text != text:
        with open(manifest, "w", encoding="utf-8") as f:
            f.write(new_text)
        print("[ok] Patched PpssppActivity excludeFromRecents=true")

def inject_thor_bridge(root: str) -> None:
    target_dir = os.path.join(root, "android", "src", "org", "ppsspp", "ppsspp", "duo")
    os.makedirs(target_dir, exist_ok=True)
    out = os.path.join(target_dir, "ThorBridgeClient.java")
    code = """package org.ppsspp.ppsspp.duo;

import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.nio.charset.StandardCharsets;

public final class ThorBridgeClient {
    private static final String BASE = "http://127.0.0.1:47620";

    public static void postTelemetryAsync(final String jsonPayload) {
        new Thread(() -> {
            try {
                HttpURLConnection conn = (HttpURLConnection) new URL(BASE + "/telemetry").openConnection();
                conn.setRequestMethod("POST");
                conn.setConnectTimeout(300);
                conn.setReadTimeout(300);
                conn.setDoOutput(true);
                conn.setRequestProperty("Content-Type", "application/json; charset=utf-8");
                byte[] bytes = jsonPayload.getBytes(StandardCharsets.UTF_8);
                try (OutputStream os = conn.getOutputStream()) {
                    os.write(bytes);
                }
                conn.getResponseCode();
                conn.disconnect();
            } catch (Throwable ignored) {}
        }, "StrataBridgeTx").start();
    }
}
"""
    with open(out, "w", encoding="utf-8") as f:
        f.write(code)
    print(f"[ok] Wrote {out}")

def main():
    root = sys.argv[1] if len(sys.argv) > 1 else "ppsspp-duo"
    patch_manifest(root)
    inject_thor_bridge(root)

if __name__ == "__main__":
    main()
