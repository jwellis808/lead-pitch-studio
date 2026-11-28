#!/usr/bin/env bash
# Install everything the SOP's scripts need. Idempotent; safe to re-run.
# Used as the Codex environment setup script and run once per task on Perplexity Computer.
set -u
cd "$(dirname "$0")/.."
SUDO=""; [ "$(id -u)" != "0" ] && command -v sudo >/dev/null && SUDO="sudo"
have() { command -v "$1" >/dev/null 2>&1; }

# System packages: ffmpeg + Inter fonts (+ fontconfig).
if have apt-get; then
  NEED=""
  have ffmpeg || NEED="$NEED ffmpeg"
  [ -d /usr/share/fonts/opentype/inter ] || NEED="$NEED fonts-inter"
  have fc-list || NEED="$NEED fontconfig"
  if [ -n "$NEED" ]; then $SUDO apt-get update -y >/dev/null && $SUDO apt-get install -y $NEED >/dev/null || echo "WARN: apt-get install failed for:$NEED"; fi
fi

# Python: Pillow.
python3 -c "import PIL" 2>/dev/null || python3 -m pip install --quiet Pillow || python3 -m pip install --quiet --user Pillow

# Node: Playwright + Chromium (repo-local, from package.json).
if ! node -e "require('playwright')" 2>/dev/null; then npm install --no-audit --no-fund --silent; fi
node -e "require('playwright').chromium.launch().then(b=>b.close())" 2>/dev/null || npx --yes playwright install --with-deps chromium

bash scripts/doctor.sh
