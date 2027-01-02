#!/usr/bin/env bash
# Export the Gettysburg Sim web build, with the narrator endpoint compiled in.
#
#   tools/export-web.sh <out-dir> [narrator-base-url]
#
# The narrator endpoint is a DEPLOYMENT SETTING, not a fact about the
# source. scripts/narrator_panel.gd ships with DEFAULT_BASE empty and
# reads NARRATOR_URL from the environment, so a desktop build can be
# pointed anywhere without a rebuild. A browser build has no
# environment, so for a web build the endpoint has to be compiled in.
#
# This script does that substitution on the working tree and puts the
# file back afterwards, so the repository keeps no host name and no
# build can quietly ship somebody else's endpoint. It fails loudly if
# the pattern is not found, and it fails if a build is requested with
# no endpoint while the source names one. A silently un-narrated
# build is the failure this exists to prevent.

set -euo pipefail

OUT="${1:-}"
NARRATOR="${2:-}"
if [ -z "$OUT" ]; then
  echo "usage: tools/export-web.sh <out-dir> [narrator-base-url]" >&2
  exit 2
fi

GODOT="${GODOT_BIN:-$HOME/godot/Godot_v4.4.1-stable_linux.arm64}"
SRC="$(cd "$(dirname "$0")/.." && pwd)"
PANEL="$SRC/scripts/narrator_panel.gd"

if [ ! -x "$GODOT" ]; then
  echo "export-web: godot not found at $GODOT (set GODOT_BIN)" >&2
  exit 3
fi

BAK="$(mktemp)"
cp "$PANEL" "$BAK"
restore() { cp "$BAK" "$PANEL"; rm -f "$BAK"; }
trap restore EXIT

python3 - "$PANEL" "$NARRATOR" <<'PYEOF'
import re, sys

path, narrator = sys.argv[1], sys.argv[2]
src = open(path, encoding="utf-8").read()
pat = re.compile(r'^const DEFAULT_BASE := ".*"$', re.M)
m = pat.search(src)
if not m:
    sys.exit("export-web: DEFAULT_BASE not found in scripts/narrator_panel.gd")
old = m.group(0)
if not narrator:
    if old != 'const DEFAULT_BASE := ""':
        sys.exit("export-web: no narrator URL given, but the source names one: " + old)
    print("export-web: no narrator endpoint (the source is empty on purpose)")
else:
    if "\\" in narrator or '"' in narrator:
        sys.exit("export-web: the narrator URL must not contain a quote or a backslash")
    new = 'const DEFAULT_BASE := "%s"' % narrator
    src = src[:m.start()] + new + src[m.end():]
    open(path, "w", encoding="utf-8").write(src)
    print("export-web: narrator endpoint compiled in: " + narrator)
PYEOF

mkdir -p "$OUT"
"$GODOT" --headless --path "$SRC" --export-release "Web" "$OUT/index.html"

for f in index.html index.js index.wasm index.pck; do
  if [ ! -s "$OUT/$f" ]; then
    echo "export-web: $f missing or empty in $OUT" >&2
    exit 4
  fi
done

# The library's recorded clips do not travel inside the pck: the player
# fetches one over HTTP the first time that line is spoken, so the page
# does not carry the library and the first download does not grow with
# it. Only the lines the library names are copied; the old period
# voices (h03, h04, h09) are named by no line, so they do not ship.
python3 - "$SRC" "$OUT" <<'PYEOF'
import json, os, shutil, sys

src, out = sys.argv[1], sys.argv[2]
lib = os.path.join(src, "narrator", "assets", "library.json")
if not os.path.exists(lib):
    sys.exit("export-web: narrator/assets/library.json is missing")
lines = json.load(open(lib, encoding="utf-8")).get("lines", [])
dest = os.path.join(out, "narrator", "assets")
os.makedirs(dest, exist_ok=True)
copied = 0
for line in lines:
    name = str(line.get("file") or "")
    if not name:
        continue
    source = os.path.join(src, "narrator", "assets", name)
    if not os.path.exists(source):
        sys.exit("export-web: the library names a clip that is not there: " + name)
    shutil.copyfile(source, os.path.join(dest, name))
    copied += 1
print("export-web: %d library clips copied beside the page" % copied)
PYEOF

echo "export-web: wrote $OUT"
sha256sum "$OUT"/index.wasm "$OUT"/index.pck
du -b "$OUT"/index.pck "$OUT"/index.wasm "$OUT"/index.html "$OUT"/narrator/assets 2>/dev/null
