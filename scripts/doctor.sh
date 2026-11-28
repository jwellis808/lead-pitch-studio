#!/usr/bin/env bash
# Check that this machine can run the SOP. Prints OK/MISSING per dependency; exit 1 if anything is missing.
cd "$(dirname "$0")/.."
fail=0
check() { if eval "$2" >/dev/null 2>&1; then echo "OK       $1"; else echo "MISSING  $1  -> $3"; fail=1; fi; }
check "python3"            "python3 --version"                                   "install Python 3"
check "Pillow"             "python3 -c 'import PIL'"                             "bash scripts/setup.sh"
check "node"               "node --version"                                      "install Node 18+"
check "playwright"         "node -e \"require('playwright')\""                   "bash scripts/setup.sh"
check "chromium"           "node -e \"require('playwright').chromium.launch().then(b=>b.close())\"" "npx playwright install --with-deps chromium"
check "ffmpeg"             "ffmpeg -version"                                     "apt-get install ffmpeg"
check "Inter fonts"        "test -f /usr/share/fonts/opentype/inter/Inter-Bold.otf" "apt-get install fonts-inter"
check "curl"               "curl --version"                                      "apt-get install curl"
check "git"                "git --version"                                       "apt-get install git"
exit $fail
