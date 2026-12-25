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

## Описание программы

### Что это и для чего

UVtools открывает готовые файлы для фотополимерных принтеров (после слайсера) и
проверяет их до печати: острова без опоры, ловушки смолы, присоски, касание
краёв экрана. Умеет исправлять ошибки, менять экспозицию, переводить файл в
формат другого принтера и создавать калибровочные тесты.

### Установка

От root:

```bash
apt-get update && apt-get install uvtools
```

### Настройка

Настройки в окне File → Settings: папки, число потоков, цвета, правила поиска
ошибок. Для командной строки полезны ключи `--memory-reserve` (сколько ГБ
оставить системе) и `--cache-folder`.

### Как пользоваться

1. Открыть файл из слайсера: `uvtools файл.pm5s` или перетащить в окно.
2. Вкладка Issues → Detect: найдёт острова, ловушки, перегрузки.
3. Просмотреть список и нажать Repair для автоматического исправления. Большие
   острова лучше исправить опорами в слайсере.
4. При необходимости Tools: экспозиция, калибровочные модели, поворот.
5. Сохранить под новым именем и печатать.

Для Anycubic Photon Mono M5s Pro: экран 13312×5120, файл `.pm5s` готовит
Lychee Slicer (`lycheeslicer`).

### Примеры

Проверить файл без графики:

```bash
uvtoolscmd print-issues модель.pm5s
```

Искать только острова и ловушки смолы, крупные первыми:

```bash
uvtoolscmd print-issues -i -r --sort-area модель.pm5s
```

Команда только показывает ошибки. Исправляет их окно программы (Repair).

Посмотреть и изменить экспозицию:

```bash
uvtoolscmd print-properties модель.pm5s | grep -i exposure
uvtoolscmd set-properties модель.pm5s ExposureTime=2.4 BottomExposureTime=30 -o модель-2.4.pm5s
```

Перевести в формат другого принтера:

```bash
uvtoolscmd convert модель.sl1 ctb модель.ctb
```

Выгрузить слои картинками:

```bash
uvtoolscmd extract модель.pm5s слои -c Layers
```

### Быстрые команды

| Задача | Команда |
|---|---|
| какие форматы умеет | `uvtoolscmd print-formats` |
| какие принтеры знает | `uvtoolscmd print-machines` |
| свойства файла | `uvtoolscmd print-properties файл` |
| сравнить два файла | `uvtoolscmd compare a.pm5s b.pm5s` |
| команды принтера (G-code) | `uvtoolscmd print-gcode файл` |
| справка по команде | `uvtoolscmd convert --help` |

### Что проверено

Имена команд и ключей сверены со справкой `uvtoolscmd`, список форматов и
принтеров получен от программы. Примеры на настоящих файлах печати не
выполнялись.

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

Проверено 22.12.2026 на 7.2.1:

- **среда .NET 11.0.1** (libcoreclr, libclrjit, System.*.dll): программа
  самодостаточная. В p11 есть только `dotnet-runtime-11.0` 11.0.0~rc.1, а
  программа собрана под 11.0.1, поэтому среда встроенная. Когда в p11
  появится 11.0.1 или новее, можно перейти на системную: убрать файлы
  среды, в `UVtools.runtimeconfig.json` `includedFrameworks` заменить на
  `framework`, проверить запуск. `update-sources.sh` печатает обе версии.
- **libcvextern.so** (Emgu CV: OpenCV 4 с C-обёрткой) и **libSkiaSharp.so**:
  обёртки .NET под конкретные сборки; системные opencv и skia их не
  заменяют (другой ABI). Пакет libSkiaSharp есть в Sisyphus, но в p11 его не
  собрать: нет dng-sdk, piex и wuffs (`../SYSTEM-LIBS.md`).
- **liblz4.so** 1.11.1: в lz4 1.9.4 из p11 нет 9 функций, которые объявляет
  программа.
- **libzstd.so** и **libHarfBuzzSharp.so** заменены ссылками на
  `/lib64/libzstd.so.1` (libzstd) и `/usr/lib64/libharfbuzz.so.0`
  (libharfbuzz): нужные функции там есть. Зависимость на них задана именами
  пакетов: зависимость по пути apt p11 не разрешает.
- **libcoreclrtraceptprovider.so** удалён (трассировка LTTng не нужна,
  иначе пакет требовал бы liblttng-ust.so.0); удалены `*.pdb` и
  демонстрационный файл.

Через dlopen программа открывает системные ICU, OpenSSL, X11 и OpenGL,
они перечислены в `Requires`.
