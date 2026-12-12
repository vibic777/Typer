# Typer

**Русский** | [English](#english)

Typer — небольшая программа для Windows, которая вводит текст из файла или редактора в целевое поле с помощью событий клавиатуры. Для символов, доступных на выбранной раскладке, Typer посылает отдельные события нажатия и отпускания клавиш; для символов без соответствующей клавиши использует Unicode-события Windows. Она предназначена для повторного ввода текста, которым вы вправе пользоваться. Typer не извлекает текст с веб-сайтов, не снимает DRM и не обходит технические средства контроля доступа. Иконка приложения изображает клавиатуру и курсор ввода.

## Возможности

- Имитирует нажатие и отпускание клавиш по текущей раскладке, а для редких символов использует Unicode-ввод Windows.
- Не считывает буфер обмена автоматически и не подключается к сети во время работы. Текст можно вставить в редактор стандартной командой Windows.
- Поддерживает TXT в кодировках UTF-8, UTF-16 и Windows-1251.
- Позволяет загрузить файл или вставить текст напрямую в поле редактора.
- Позволяет переключать место вывода: текущее поле под курсором или заранее выбранное окно.
- Позволяет отдельно щёлкнуть по полю и поставить туда курсор ввода перед набором.
- Позволяет выбрать целевое окно кнопкой Select.
- Показывает цветной индикатор и меняет иконку окна/панели задач при запуске, наборе и остановке.
- Показывает цветной индикатор подготовки, набора, остановки и завершения.
- Показывает ход ввода и позволяет остановить процесс.
- Поддерживает NumLock как запуск/остановку с отдельным визуальным переключателем.
- Позволяет настроить задержку между символами для совместимости с медленными полями ввода.
- Позволяет сворачивать окно в системный трей или запускать программу сразу свёрнутой; в контекстном меню трея есть команды открытия, старта, остановки и закрытия.

Программа работает в Windows и использует встроенные Python-модули Tkinter и Windows API. Для запуска из исходников нужен Python 3 с Tkinter. Для portable-сборки используется PyInstaller; на другом компьютере Python не требуется.

## Как пользоваться

1. Запустите `start_typer.bat` (нужен Python 3 с Tkinter) или portable-файл `dist/Typer.exe`.
2. Выберите источник **«Файл»** и нажмите **«Выбрать TXT…»**, либо выберите **«Вставленный текст»** и вставьте содержимое в поле.
3. В разделе **«Куда вводить»** выберите один из способов:
   - **«Текущее поле»** — печатать туда, где курсор уже находится в момент горячей клавиши.
   - **«Выбранное окно»** — нажмите **«Выбрать окно»**, затем щёлкните по пустой области или заголовку окна.
   - **«Щёлкнуть по полю»** — нажмите **«Поставить курсор»**, затем щёлкните именно в текстовое поле, куда нужно вводить.

   Typer свернётся на время выбора. Щелчок передаётся выбранному приложению, поэтому для второго режима выбирайте безопасную область, а для третьего — нужное текстовое поле.
4. Настройте задержку между символами. Ноль означает максимально быструю отправку.
5. Нажмите **Ctrl+Shift+C** для запуска и **Ctrl+Shift+X** для остановки.
6. По желанию включите визуальный предохранитель NumLock. Если перед нажатием NumLock находится в состоянии **OFF**, ввод запускается в текущем активном поле; если в состоянии **ON** — останавливается. Это альтернатива Ctrl+Shift+C/X; отключите предохранитель, чтобы NumLock-команды не обрабатывались.
7. Отметьте **«Сворачивать в трей при закрытии окна»**, чтобы крестик скрывал окно, оставляя Typer запущенным. Отметьте **«Запускать программу свёрнутой»**, чтобы при последующих запусках окно сразу уходило в трей. Настройки хранятся локально в профиле пользователя. Правый щелчок по значку Typer в трее открывает меню: **Открыть программу**, **Старт**, **Стоп** и **Закрыть программу**.

Если целевое окно не выбрано, ввод идёт в активное окно. Не переключайте фокус во время печати. Щелчок для выбора окна передаётся этому окну.

Для RDP Typer отправляет клавиатурные события в локальное активное окно RDP-клиента. Клиент передаёт их удалённому рабочему столу, когда окно RDP активно и захватывает клавиатуру; выберите окно RDP кнопкой Select или оставьте его активным.

Если приложение теряет символы, увеличьте задержку, например до 30–50 мс. Перенос строки отправляется как клавиша Enter; поведение зависит от целевого поля. Эмодзи и отдельные символы могут обрабатываться различными приложениями по-разному.

## Назначение и правомерное использование

Некоторые приложения и сайты отключают копирование или вставку. Это может создавать трудности при работе с материалами, к которым пользователь уже имеет законный доступ, а также для людей, которым удобнее использовать альтернативный способ ввода. Typer помогает вручную перенести предоставленный пользователем текст в активное поле, когда такой ввод допустим.

Typer не определяет, кому принадлежит текст и разрешено ли его повторное использование. Пользователь отвечает за наличие прав или иных законных оснований для копирования, ввода, хранения и передачи текста. Соблюдайте авторские и смежные права, условия лицензии и использования сервиса, требования конфиденциальности, защиты персональных данных и информационной безопасности. Не используйте программу для обхода DRM, платного доступа, технических ограничений, антибот-защиты или запретов, установленных владельцем сервиса. При сомнениях запросите разрешение или воспользуйтесь доступным официальным способом экспорта либо альтернативным форматом.

Описание возможных неудобств не является юридическим заключением и не означает, что ограничение копирования автоматически нарушает чьи-либо права. Правовая оценка зависит от юрисдикции, типа материала, характера доступа и конкретных обстоятельств.

## Сборка portable EXE

Запустите `build.bat`. Скрипт создаст локальное окружение сборки, установит PyInstaller и Pillow, сгенерирует иконки из `build_icon.py` и соберёт `dist/Typer.exe`. Если подходящего Python с Tkinter нет, скрипт автоматически скачает официальный runtime с python.org. Для очистки временных файлов запустите `clean.bat`; спецификация PyInstaller сохраняется.

## Конфиденциальность

Typer читает выбранный файл или содержимое редактора локально и отправляет его в активное окно как клавиатурный ввод. Программа не передаёт текст на сервер и не сохраняет копию исходного файла. Учитывайте, что целевое приложение или сайт может обрабатывать и сохранять введённый текст согласно своим настройкам и правилам.

---

<a id="english"></a>

## English

Typer is a small Windows utility that types text from a file or editor into a target field using keyboard input events. For characters available on the selected layout, Typer sends separate key-down and key-up events; characters without a corresponding key use Windows Unicode input events. It is intended for re-entering text you are entitled to use. Typer does not extract text from websites, remove DRM, or bypass technical access controls. Its icon depicts a keyboard and a typing cursor.

### Features

- Simulates key-down and key-up events for the active layout, using Windows Unicode input for characters without a physical key.
- Does not read the clipboard automatically or connect to the network while running. You can paste text into the editor using the standard Windows paste command.
- Supports TXT files encoded as UTF-8, UTF-16, or Windows-1251.
- Lets you load a file or paste text directly into the editor.
- Lets you switch output between the current caret location and a selected window.
- Lets you click a text field to place the caret before typing.
- Lets you select a target window with the Select button.
- Shows a colored indicator and changes the window/taskbar icon for preparation, typing, stopping, and completion.
- Shows progress and provides a stop shortcut.
- Supports NumLock start/stop with a separate visible toggle.
- Lets you adjust the per-character delay for compatibility with slower input fields.
- Can minimize to the system tray or start minimized. The tray context menu provides Open, Start, Stop, and Exit commands.

Typer runs on Windows and uses the built-in Python Tkinter module and Windows API. Running from source requires Python 3 with Tkinter. The portable build uses PyInstaller and does not require Python on the target computer.

### How to use

1. Run `start_typer.bat` (requires Python 3 with Tkinter) or the portable `dist/Typer.exe`.
2. Choose **«Файл»** and click **«Выбрать TXT…»**, or choose **«Вставленный текст»** and paste text into the editor. The current interface labels are in Russian.
3. Under **«Куда вводить»**, choose one of the three modes:
   - **«Текущее поле»** types where the caret is when you press the hotkey.
   - **«Выбранное окно»** uses **«Выбрать окно»**, then you click a blank area or title bar.
   - **«Щёлкнуть по полю»** uses **«Поставить курсор»**, then you click the exact text field.

   Typer minimizes while selecting. The click is delivered to the target application, so choose a safe area in window mode and the intended text field in caret mode.
4. Adjust the character delay if needed. Zero sends input as fast as possible.
5. Press **Ctrl+Shift+C** to start and **Ctrl+Shift+X** to stop.
6. Optionally enable the NumLock safety toggle. If NumLock is **OFF before the key press**, typing starts in the currently active field; if it is **ON before the press**, typing stops. This is an alternative to Ctrl+Shift+C/X. Turn the toggle off to ignore NumLock.
7. Select **«Сворачивать в трей при закрытии окна»** to keep Typer running in the tray when closing its window. Select **«Запускать программу свёрнутой»** to start it minimized to the tray. These preferences are stored locally in your user profile. Right-click the Typer tray icon for **Открыть программу**, **Старт**, **Стоп**, or **Закрыть программу**.

In **«Текущее поле»** mode, the foreground window captured when the start hotkey is pressed receives keyboard input. Keep the intended field focused; Typer refuses to type into its own window. **«Щёлкнуть по полю»** also clicks the actual target field before typing, which is useful when the caret needs to be repositioned.

For RDP, use **«Текущее поле»** with the remote input field focused, or use **«Щёлкнуть по полю»** to click the input field in the remote desktop. Typer sends keyboard events to the local RDP client, which forwards them to the remote desktop while it has keyboard focus. No software can guarantee input if the target application or RDP client rejects or redirects keyboard input.

If characters are missed, increase the delay, for example to 30–50 ms. Line breaks are sent as Enter key presses, and the target field determines how they behave. Emoji and some special characters may be handled differently by different applications.

### Purpose and lawful use

Some applications and websites disable copying or pasting. This can make it harder to work with material a user can lawfully access, or to use an alternative input method. Typer helps transfer user-provided text into the active field when that input is permitted.

Typer cannot determine who owns the text or whether reuse is authorized. You are responsible for having the rights or other lawful basis to copy, enter, store, and transmit the text. Respect copyright and related rights, license and service terms, privacy and data-protection requirements, and information-security rules. Do not use the program to bypass DRM, paid access, technical restrictions, anti-bot protections, or restrictions imposed by a service owner. If in doubt, request permission or use an official export option or alternative format.

This description of possible inconvenience is not legal advice and does not mean that a copy restriction automatically violates anyone's rights. The legal position depends on the jurisdiction, the material, the type of access, and the circumstances.

### Build the portable executable

Run `build.bat`. The script creates a local build environment, installs PyInstaller and Pillow, generates the icons from `build_icon.py`, and builds `dist/Typer.exe`. If no suitable Python installation with Tkinter is available, it automatically downloads the official runtime from python.org. Run `clean.bat` to remove temporary build files; the PyInstaller spec is preserved.

### Privacy

Typer reads the selected file or editor contents locally and sends them to the active window as keyboard input. It does not upload text to a server or save another copy of the source file. The target application or website may process and store the entered text under its own settings and terms.
