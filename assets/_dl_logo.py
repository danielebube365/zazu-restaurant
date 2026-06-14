#!/usr/bin/env python3
"""Download ZAZU's IG profile picture (the official logo) via post embed."""
import re, subprocess, sys, html as ihtml

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0 Safari/537.36"

def curl_get(url, output=None, referer=None):
    cmd = ["curl", "-sL", "--max-time", "60", "-A", UA]
    if referer: cmd += ["-e", referer]
    if output: cmd += ["-o", output]
    cmd.append(url)
    r = subprocess.run(cmd, capture_output=not output, text=False)
    if r.returncode != 0:
        raise RuntimeError(f"curl exit {r.returncode}")
    return r.stdout

# Grab the embed of a known-public ZAZU post; that page contains their profile pic URL
text = curl_get("https://www.instagram.com/p/C-m45hyPWPI/embed").decode("utf-8", errors="replace")
text = ihtml.unescape(text)

# profile pics live at t51.82787-19. Pull the URL and bump to 320x320 if possible.
m = re.search(r'(https://[a-zA-Z0-9._-]*fbcdn\.net/v/t51\.82787-19/[^"\s<>]+?\.jpg(?:\?[^"\s<>]*)?)', text)
if not m:
    print("ERR: no profile pic URL in embed", file=sys.stderr)
    sys.exit(1)
url = m.group(1)
# bump to 320x320 (higher res than the default 150x150 thumbnail)
url_320 = re.sub(r's150x150', 's320x320', url)
print("Attempting 320x320:", url_320[:120])
try:
    curl_get(url_320, output="logo.jpg", referer="https://www.instagram.com/")
    import os
    if os.path.getsize("logo.jpg") < 4000:
        raise RuntimeError("too small")
    print(f"OK logo.jpg ({os.path.getsize('logo.jpg'):,} bytes)")
except Exception as e:
    print(f"320 failed ({e}), falling back to original size")
    curl_get(url, output="logo.jpg", referer="https://www.instagram.com/")
    import os
    print(f"OK logo.jpg ({os.path.getsize('logo.jpg'):,} bytes)")
