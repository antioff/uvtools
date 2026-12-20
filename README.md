# uvtools: gear-репозиторий для AltLinux (p11)

Пакет `uvtools`: перепаковка официальной сборки UVtools для Linux x64 в
`/opt/UVtools`. Программа для файлов фотополимерной печати MSLA/DLP:
просмотр слоёв, поиск островов и ловушек смолы, исправление, поддержки,
калибровочные тесты экспозиции, преобразование форматов. Поддерживает
форматы Anycubic Photon Workshop, в том числе Photon Mono M5s Pro.

Команды: `uvtools` (графическая, ярлык «UVtools» в меню Графика),
`uvtoolscmd` (командная строка).

Upstream: https://github.com/sn4k3/UVtools, лицензия AGPL-3.0.
Зеркало на GitHub: `antioff/uvtools` (публичный, без архива программы).

## Что в репозитории

| Путь | Что это |
|---|---|
| `uvtools.spec` | spec, подробности в комментариях |
| `files/UVtools_linux-x64.zip` | архив upstream как есть (в git локально, на GitHub нет) |
| `files/UVtools_linux-x64.zip.sha256` | его SHA256 и исходное имя с версией |
| `files/UVtools.svg` | значок из исходников upstream (UVtools.CAD) |
| `files/uvtools.desktop` | ярлык меню |
| `fetch-sources.sh` | докачать архив в клоне с GitHub (зовёт build-gear.sh) |
| `update-sources.sh` | обновление до нового релиза |
| `.github-exclude` | архив не выкладывается на GitHub (размер) |

## Сборка и выкладка

```bash
~/aflinux/git/RPM/build-gear.sh uvtools
```

## Обновление

```bash
cd ~/aflinux/git/RPM/uvtools
./update-sources.sh        # скачать новый архив, sha256, значок, spec
./update-sources.sh -c     # то же, коммит, тег, сборка и выкладка
```

Вручную: скачать `UVtools_linux-x64_vX.Y.Z.zip` со страницы релиза в
`files/UVtools_linux-x64.zip`, `sha256sum` в `files/UVtools_linux-x64.zip.sha256`
(с именем исходного файла), в spec `Version`, `Release: alt1`,
`add_changelog`, `git add -A && git commit && gear-create-tag`, сборка.

## Что встроено и почему

Проверено 20.12.2026 на 7.2.1:

- **среда .NET 11.0.1** (libcoreclr, libclrjit, System.*.dll): программа
  самодостаточная. В p11 есть только `dotnet-runtime-11.0` 11.0.0~rc.1, а
  программа собрана под 11.0.1, поэтому среда встроенная. Когда в p11
  появится 11.0.1 или новее, можно перейти на системную: убрать файлы
  среды, в `UVtools.runtimeconfig.json` `includedFrameworks` заменить на
  `framework`, проверить запуск. `update-sources.sh` печатает обе версии.
- **libcvextern.so** (Emgu CV: OpenCV 4 с C-обёрткой), **libSkiaSharp.so**,
  **libHarfBuzzSharp.so**: обёртки .NET под конкретные сборки; системные
  opencv, skia и harfbuzz их не заменяют (другой ABI).
- **liblz4.so** 1.11.1 и **libzstd.so**: в p11 lz4 1.9.4; вызываются через
  P/Invoke в версии, под которую собрана программа, оставлены встроенные.
- **libcoreclrtraceptprovider.so** удалён (трассировка LTTng не нужна,
  иначе пакет требовал бы liblttng-ust.so.0); удалены `*.pdb` и
  демонстрационный файл.

Через dlopen программа открывает системные ICU, OpenSSL, X11 и OpenGL,
они перечислены в `Requires`.
