# uvtools.spec - MSLA/DLP resin 3D print file utility,
# packaged for ALT Linux p11 (AltLinux).
#
# NOTE (ASCII header): rpmbuild in ALT checks the beginning of a spec file
# and refuses it ("does not appear to be a specfile") when it contains
# non-ASCII bytes. This English header is therefore kept longer than 1 KiB
# and all detailed comments in Russian follow below it. Do not shorten it
# and do not put Russian text above the line of dashes.
#
# Package summary: UVtools views, analyses, repairs and converts MSLA/DLP
# resin 3D printer files (Anycubic Photon Workshop formats including
# the Photon Mono M5s Pro, Chitubox, Elegoo, Prusa SL1 and many others):
# layer preview, islands and resin traps detection, supports, exposure
# calibration tests, pixel dimming, file format conversion. Used with
# the Anycubic Photon Mono M5s Pro printer.
#
# Upstream: https://github.com/sn4k3/UVtools (AGPL-3.0).
# This is a repack of the vendor binary distribution: the vendor files are
# kept in git unchanged (or fetched by fetch-sources.sh when too big for
# GitHub) and installed as is; nothing is compiled here.
#
# Build: ~/aflinux/git/RPM/build-gear.sh uvtools (hasher p11).
# Update: ./update-sources.sh [-c] (downloads or picks up the new vendor
# release, sets Version and Release, adds a changelog entry).
# Maintainer notes: README.md in this repository.
# -------------------------------------------------------------------------
# Пакет uvtools: перепаковка официального архива UVtools для Linux x64
# (самодостаточная сборка .NET 11 + Avalonia + Emgu CV) в /opt/UVtools.
# Команды: uvtools (графическая), uvtoolscmd (командная строка).
# Для Anycubic Photon Mono M5s Pro: открыть .pm5s/.pwmb, проверить
# острова и ловушки смолы, поправить, сохранить; калибровочные тесты
# экспозиции (Tools -> Calibration).
#
# Что встроено (README.md, раздел «Что встроено и почему»):
#  - среда .NET 11.0.1: в p11 dotnet 11 только RC (11.0.0~rc.1),
#    программа собрана под 11.0.1, поэтому остаётся встроенная;
#  - libcvextern.so (Emgu CV, OpenCV 4 с обёрткой C), libSkiaSharp.so:
#    обёртки .NET со своим C API, системные opencv и skia их не заменяют;
#  - liblz4.so 1.11.1: в lz4 1.9.4 из p11 нет 9 функций, которые
#    объявляет обёртка программы;
# Заменено системным (ссылки с именами, которые ищет .NET):
#  - libzstd.so -> libzstd.so.1 (libzstd p11);
#  - libHarfBuzzSharp.so -> libharfbuzz.so.0 (libharfbuzz p11): это
#    обычный HarfBuzz под другим именем файла, C API тот же;
#  - libcoreclrtraceptprovider.so удаляется: трассировка LTTng не нужна, а
#    она тянула бы liblttng-ust.so.0.
# Отладочные .pdb и демонстрационный файл удаляются.
#
# Зависимости: AutoReq по ELF (glibc, libstdc++, zlib, fontconfig) плюс
# то, что .NET и Avalonia открывают через dlopen (ICU, OpenSSL, X11,
# OpenGL): Requires ниже. AutoProv выключен, чтобы встроенные .so не
# объявлялись как системные. Внутренняя libmscordaccore.so в пропуске.

%define appdir /opt/UVtools

Name: uvtools
Version: 7.2.1
Release: alt2
Summary: MSLA/DLP resin 3D print file viewer, repair and conversion tool
License: AGPL-3.0
Group: Graphics
Url: https://github.com/sn4k3/UVtools
Packager: antioff <nobody@altlinux.org>
ExclusiveArch: x86_64

Source0: UVtools_linux-x64.zip
Source1: UVtools.svg
Source2: uvtools.desktop

BuildRequires: unzip
# для поиска зависимостей libSkiaSharp.so (find-requires в hasher)
BuildRequires: libfontconfig1

AutoReq: yes
AutoProv: no
%add_findreq_skiplist %appdir/libmscordbi.so
# ссылки на системные библиотеки дают зависимость по пути, которую apt p11 не
# разрешает; вместо неё в Requires имена пакетов
%filter_from_requires /^\/usr\/lib64\/libharfbuzz\.so/d
%filter_from_requires /^\/usr\/lib64\/libzstd\.so/d
%brp_strip_none %appdir/*
%set_verify_elf_method relaxed
%set_debuginfo_skiplist %appdir/*

# открываются через dlopen: ICU (System.Globalization), OpenSSL
# (System.Security.Cryptography), X11 и OpenGL (Avalonia)
Requires: libicu74 libssl3 libX11 libICE libSM libXrandr libXcursor libXi libGL libEGL fontconfig
# заменяют встроенные libzstd.so и libHarfBuzzSharp.so
Requires: libzstd libharfbuzz

%description
UVtools is a MSLA/DLP 3D printing file analysis, calibration, repair,
conversion and manipulation tool. It supports Anycubic Photon Workshop
files (including Photon Mono M5s Pro), Chitubox, Elegoo, Prusa SL1 and
many other formats.

%prep
%setup -c -T
unzip -q %SOURCE0

%install
mkdir -p %buildroot%appdir
cp -a . %buildroot%appdir/
cd %buildroot%appdir
rm -f *.pdb UVtools_demo_file.sl1s libcoreclrtraceptprovider.so UVtools.sh
# заменено системным (см. комментарий в начале)
rm -f libzstd.so libHarfBuzzSharp.so
chmod 755 UVtools UVtoolsCmd createdump *.so
ln -s ../../%_lib/libzstd.so.1 libzstd.so
ln -s ../..%_libdir/libharfbuzz.so.0 libHarfBuzzSharp.so
# команды в PATH
mkdir -p %buildroot%_bindir
cat > %buildroot%_bindir/uvtools <<'EOF2'
#!/bin/sh
exec /opt/UVtools/UVtools "$@"
EOF2
cat > %buildroot%_bindir/uvtoolscmd <<'EOF2'
#!/bin/sh
exec /opt/UVtools/UVtoolsCmd "$@"
EOF2
chmod 755 %buildroot%_bindir/uvtools %buildroot%_bindir/uvtoolscmd
install -pDm644 %SOURCE1 %buildroot%_iconsdir/hicolor/scalable/apps/uvtools.svg
install -pDm644 %SOURCE2 %buildroot%_desktopdir/uvtools.desktop

%files
%appdir
%_bindir/uvtools
%_bindir/uvtoolscmd
%_iconsdir/hicolor/scalable/apps/uvtools.svg
%_desktopdir/uvtools.desktop

%changelog
* Tue Dec 22 2026 antioff <nobody@altlinux.org> 7.2.1-alt2
- system zstd and HarfBuzz instead of the bundled ones

* Sun Dec 20 2026 antioff <nobody@altlinux.org> 7.2.1-alt1
- Initial repack of the upstream UVtools_linux-x64_v7.2.1.zip for p11
  (AltLinux).
