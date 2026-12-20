#!/bin/sh -eu
# Скачать архив UVtools для Linux x64, если его нет в files/.
#
# Зачем: на GitHub (github.com/antioff/uvtools) архив программы (около
# 95 МБ, предел GitHub 100 МБ) не выкладывается, зеркало собирается из
# истории без files/UVtools_linux-x64.zip (см. ../push-github.sh и
# .github-exclude). В клоне с GitHub файла нет, и этот скрипт его скачивает
# с релиза upstream той версии, что в spec, сверяет sha256 с
# files/UVtools_linux-x64.zip.sha256 и добавляет в индекс git (git add -f),
# чтобы его увидел gear --commit.
#
# Вызывается из ../build-gear.sh перед сборкой. Код выхода: 0 всё на месте,
# 10 файл скачан и добавлен в индекс, другое: ошибка.
G="$(cd "$(dirname "$(readlink -f "$0")")" && pwd)"
cd "$G"
DST=files/UVtools_linux-x64.zip
[ -s "$DST" ] && exit 0
V="$(sed -n 's/^Version:[[:space:]]*//p' uvtools.spec | head -1)"
SUM="$(cut -d' ' -f1 "$DST.sha256")"
URL="https://github.com/sn4k3/UVtools/releases/download/v$V/UVtools_linux-x64_v$V.zip"
echo "fetch-sources: $URL"
curl -fL --progress-bar -o "$DST.part" "$URL"
if [ "$(sha256sum "$DST.part" | cut -d' ' -f1)" != "$SUM" ]; then
	rm -f "$DST.part"
	echo "fetch-sources: sha256 mismatch for $V" >&2
	exit 1
fi
mv -f "$DST.part" "$DST"
git add -f "$DST"
echo "fetch-sources: ok, sha256 $SUM"
exit 10
