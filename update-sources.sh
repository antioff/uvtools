#!/bin/sh -eu
# Обновить uvtools до новейшего релиза UVtools на GitHub.
#
# Что делает:
#  1) последний релиз github.com/sn4k3/UVtools (API GitHub);
#  2) если он не новее Version в spec: сообщает и ничего не меняет;
#  3) скачивает UVtools_linux-x64_v<версия>.zip в files/UVtools_linux-x64.zip,
#     сверяет SHA256 с полем digest GitHub, пишет её в
#     files/UVtools_linux-x64.zip.sha256; значок UVtools.svg из тега;
#  4) проверяет встроенную среду .NET: если в p11 появилась такая же
#     версия dotnet-runtime, пишет об этом (тогда можно перейти на
#     системную, см. README.md);
#  5) Version, Release alt1, changelog; с -c коммит, тег, сборка.
# Запуск: ./update-sources.sh [-c]
COMMIT=0
[ "${1:-}" = -c ] && COMMIT=1
G="$(cd "$(dirname "$(readlink -f "$0")")" && pwd)"
SPEC="$G/uvtools.spec"
cd "$G"
[ "$COMMIT" = 0 ] || [ -z "$(git status --porcelain)" ] || { echo "uncommitted changes, commit them first" >&2; exit 1; }
T="$(mktemp -d "${TMPDIR:-/tmp}/uvt.XXXXXX")"
trap 'rm -rf "$T"' EXIT
curl -fsS https://api.github.com/repos/sn4k3/UVtools/releases/latest > "$T/rel.json"
eval "$(python3 -I - "$T/rel.json" <<'PY'
import json, sys
d = json.load(open(sys.argv[1]))
v = d["tag_name"].lstrip("v")
a = [x for x in d["assets"] if x["name"] == "UVtools_linux-x64_v%s.zip" % v][0]
print("NEW=%s URL=%s SHA=%s" % (v, a["browser_download_url"], (a.get("digest") or "").replace("sha256:", "")))
PY
)"
OLD="$(sed -n 's/^Version:[[:space:]]*//p' "$SPEC" | head -1)"
echo "uvtools: spec $OLD, upstream $NEW"
if [ "$(rpmvercmp "$NEW" "$OLD")" -le 0 ]; then
	echo "already up to date"
	exit 0
fi
curl -fL --progress-bar -o "$T/u.zip" "$URL"
GOT="$(sha256sum "$T/u.zip" | cut -d' ' -f1)"
[ -z "$SHA" ] || [ "$SHA" = "$GOT" ] || { echo "SHA256 mismatch: GitHub $SHA, got $GOT" >&2; exit 1; }
mv -f "$T/u.zip" files/UVtools_linux-x64.zip
echo "$GOT  UVtools_linux-x64_v$NEW.zip" > files/UVtools_linux-x64.zip.sha256
curl -fsSL -o files/UVtools.svg "https://raw.githubusercontent.com/sn4k3/UVtools/v$NEW/UVtools.CAD/UVtools.svg" || echo "WARNING: icon not updated" >&2
# версия встроенной .NET и что есть в p11
NET="$(unzip -p files/UVtools_linux-x64.zip UVtools.runtimeconfig.json | python3 -c 'import json,sys; print(json.load(sys.stdin)["runtimeOptions"]["includedFrameworks"][0]["version"])')"
echo "bundled .NET $NET; p11: $(apt-cache show "dotnet-runtime-${NET%%.*}.0" 2>/dev/null | sed -n 's/^Version: //p' | head -1)"
sed -i "0,/^Version:.*/s//Version: $NEW/; 0,/^Release:.*/s//Release: alt1/" "$SPEC"
add_changelog -e "- New version $NEW (upstream UVtools_linux-x64_v$NEW.zip)." "$SPEC"
echo "updated: $OLD -> $NEW"
if [ "$COMMIT" = 1 ]; then
	git add -A
	git commit -q -m "$NEW-alt1" -m "repack of UVtools_linux-x64_v$NEW.zip"
	gear-create-tag
	"$G/../build-gear.sh" uvtools
else
	echo "next: git add -A && git commit && gear-create-tag && ../build-gear.sh uvtools"
fi
