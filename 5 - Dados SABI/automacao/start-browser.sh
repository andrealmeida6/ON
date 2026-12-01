#!/usr/bin/env bash
# Browser remoto visível: Xvfb + fluxbox + x11vnc + noVNC (porta 6080) + Chromium com CDP (9222, só localhost)
set -u
DIR="$HOME/sabi-browser"
export DISPLAY=:99
CHROME="$HOME/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome"
mkdir -p "$DIR/profile" "$DIR/logs"
pgrep -f "Xvfb :99" >/dev/null || { Xvfb :99 -screen 0 1440x900x24 >"$DIR/logs/xvfb.log" 2>&1 & sleep 1; }
pgrep -x fluxbox >/dev/null || { fluxbox >"$DIR/logs/fluxbox.log" 2>&1 & }
pgrep -x x11vnc >/dev/null || { x11vnc -display :99 -localhost -forever -shared -nopw -quiet >"$DIR/logs/x11vnc.log" 2>&1 & sleep 1; }
pgrep -f "websockify.*6080" >/dev/null || { websockify --web /usr/share/novnc 6080 localhost:5900 >"$DIR/logs/novnc.log" 2>&1 & }
pgrep -f "remote-debugging-port=9222" >/dev/null || {
  "$CHROME" --no-sandbox --disable-dev-shm-usage --disable-gpu --user-data-dir="$DIR/profile" \
    --remote-debugging-address=127.0.0.1 --remote-debugging-port=9222 \
    --no-first-run --no-default-browser-check --lang=pt-PT \
    --window-position=0,0 --window-size=1440,900 \
    https://sabi.bvdinfo.com/ >"$DIR/logs/chrome.log" 2>&1 &
}
