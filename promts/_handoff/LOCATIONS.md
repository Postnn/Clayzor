# Locations — handoff

## Текущий этап

Выполнены L00–L04 и локальная приёмка L05 из `promts/Locations/00_README.md`: анализ legacy, каркас, Search, LocationForm, SocketForm, picker return, исправления интеграции и Release на вложенном IIS. Матрица — `promts/Locations/06_INTEGRATION_ACCEPTANCE.md`. Успешные записи и socket return остаются ограниченными правами SQL и пустым `vwРозетки`; Beta archive не запрошен.

## Реализовано

- `src/Kesco.App.Web.Locations`: .NET 10 Blazor Server, Negotiate, MudBlazor, общие темы/плотности/ошибки/черновики, Windows impersonation, DS_user, OutOfProcess web.config, маршруты `/Locations/Search` и `.aspx`.
- Search по образцу `TerritorialEntitySearch`: внешний QuickSearch/Filter/Clear/Refresh toolbar, summary, серверный полный COUNT и до 100 совпадений, пометки, один путь и selected в `InvLocTreeState`, id/idloc и socket resolution. Пиктограммы Office/WorkPlace/Employees используют локальные legacy-файлы `wwwroot/styles`; размеры зависят от общей плотности.
- Правая панель: Location header/Changed, read-only характеристики и территория, ближайший принтер, пять ClayGrid (розетки, сеть, сотрудники, оборудование, лица). Сеть скрыта при пустом результате. Серверная сортировка/пагинация ROW_NUMBER с whitelist; размеры 100/60/100/50/100.
- `Clayzor.Lib.Entities/Locations` и region Locations Search в `SQLQueries.cs`: модели, state JSON, дерево и связанные запросы. Схема БД не менялась.
- L03: `LocationWriteData` реализует создание/переименование с snapshot и уникальностью, close/open, WorkPlace, Office и территорию через транзакции и legacy views. Права не дублируются в приложении — их применяют SQL-триггеры.
- `LocationForm`: `ClayEntityForm`, обязательное название до 50, путь родителя, Changed, отмена без сохранения, refresh родителя. Search имеет Add/Edit/Close/Open, интерактивные характеристики и ClaySelect территории с расширенным поиском Inventory.
- L04: `LocationSocketData` реализует INSERT/UPDATE и MOVE в одной транзакции с постоянным ID, snapshot и проверку расположения 0–5. Delete и выбор неподключённой розетки также проверяются сервером.
- `SocketForm`: название до 10, работает по умолчанию, перемещение через общий ClaySelect, read-only подключения, примечание до 100, Changed и отмена. Search получил Add/Edit/Delete и return расположения/розетки с повторной серверной проверкой.
- Черновик глобально отключён в Locations; общая реализация пригодна для включения. `DraftKeyEndpoint` перенесён из Inventory в Controls и используется обоими приложениями без прикладных копий.
- `ClayTreeView.SelectNodeAsync` для пользовательского NodeTemplate со штатным выделением/state/callback.
- Общие layout/menu/master-detail/tree-стили перенесены из Inventory app.css в Controls clay.css; специфика Locations осталась в его app.css.
- По образцу legacy Menu.Inventory.V4 создана отдельная RCL `src/Clayzor.Lib.Web.Menu.Queries`. В неё перенесены `ClayInventoryMainMenu`, URL-композиция и `ClayInventoryFormHelp`; Controls от неё не зависит. Прикладная обёртка меню удалена, справка определяется автоматически по URL.
- Inventory использует общий компонент напрямую; `URI_location_search=http://localhost:5021/Locations/Search` включает существующий пункт 1010. Проекты добавлены в `Clayzor.sln`.
- L05: `id=0` открывает пустую корневую панель; generation/LocationId отбрасывают stale-ответы списков. Восстановлены ссылки сотрудников и принтеров; подключённое оборудование сети получает ссылки через один пакетный SQL-запрос без N+1. Добавлены `LocationNetworkConnections` и characterization-тесты маршрута/return/разбора подключений.
- Локальный IIS test instance: приложение `/loc` сайта `Clayzor`, пул `Clay_Locations`, каталог `C:\WWWROOT_CLAYZOR\Locations`; PathBase проверен в Chrome.
- Документация: `promts/Locations/*`, корневой AGENTS, docs/agents/project.md, AGENTS Inventory/Locations/Menu.Queries/Tree, Inventory docs/inventory-menu.md.

## Проверки

- `dotnet build Clayzor.sln --no-restore --nologo -clp:ErrorsOnly` после интеграции origin/main — успешно, 0 ошибок (157 warnings, включая ранее существующие NuGet/analyzers).
- Полный `dotnet test Clayzor.Lib.Web.Controls.Tests.csproj` после merge и обновления Controls — **2594 passed, 0 failed, 1 skipped, всего 2595**, 56 s. Полная сборка решения после merge — 0 ошибок.
- До зелёного прогона исправлены: дубликат `/` в справке, `;` внутри page source, Dapper record mapping, конфликт query id с tree filter, квалификация `Сотрудники.DefaultPrinter`; fixture EquipmentIns изолирован от нового реального URI.
- Browser Chrome с Windows auth:
  - `?id=4`: 6 корневых узлов, 4 видимых grid (сеть пуста и скрыта), корректный Location/Changed, нет общего сбоя загрузки.
  - `?id=6&socket=1`: выбрано `#9011 CLAY_TEST_NET / Room`; 2 розетки, 6 строк сети, 1 оборудование, всего 5 grid.
  - QuickSearch `Room2`: один узел, `(!)`, summary «Найдено: 1»; очистка вернула 6 узлов и убрала summary.
  - Mobile LocationForm 390×844 подтвердил исходное перекрытие «Отмены» действиями темы/справки. После перевода MainLayout на каскад `EntityFormActions` все кнопки видны и переносятся корректно.
  - SocketForm и мобильный layout 390×844 проверены. Изменение розетки отклонено SQL-триггером с сохранением ввода и полным SQL-errorbar. Успешная запись не подтверждена из-за прав.
  - Return показывает кнопки выбора неподключённой розетки; отсутствие реального ожидающего opener корректно обрабатывается сообщением, без ложного успеха.
  - `fn_БлижайшийПринтер` после исправления пользователем вызывается без ошибок и возвращает пусто при отсутствии принтера; Search не показывает SQL-errorbar.
  - Legacy-иконки дерева загружаются из локальных `styles` (`complete=true`, `naturalWidth>0`). В Chrome: Compact — 16 px при строке 22 px, Comfortable — 18 px при строке 32 px, ExtraCompact — 16 px при строке 22 px; `scrollHeight` строк равен видимой высоте, битых изображений и переполнения нет. Снимок проверен.
  - L05 Chrome: `id=0` показывает 34 узла без выбора и ошибок; чужой `returnOrigin` отклонён. `#55` содержит пять grid, 14 equipment links и 13 employee links. Меню 1010, Ctrl+F5, отключённый черновик и отсутствие множественных overlay проверены. Mobile 390×844: scrollWidth=390, снимок проверен. Тема `classic:light → classic:dark` применена, исходная восстановлена.
  - Picker end-to-end: из новой `SocketForm` открыт Search, выбран «Арзамас», окно закрыто, значение возвращено в «Переместить в». Повторено после исправлений L05.
  - IIS `/loc`: `document.baseURI=http://localhost:9080/loc/`, 34 узла, пять grid, CSS/иконки и меню с PathBase загружаются без ошибок.
  - Release `win-x64` framework-dependent собран. SHA-256 DLL `DAD0376A2C43E1D7CD78B70C9CBF90754DC87075B819F92297527596C0F645B3`; локальная IIS-копия имеет тот же hash.
- `git diff --check` во всех затронутых существующих модулях — без ошибок; только предупреждения LF→CRLF.

## Известные ограничения

- `fn_БлижайшийПринтер` исправлен пользователем и проверен: SQL-ошибки нет, при отсутствии принтера возвращается пустое значение.
- Socket CRUD/MOVE/Delete реализованы; возврат расположения в реальный opener подтверждён. Возврат розетки не проверен: текущий `vwРозетки` пуст. Успешная запись розетки по-прежнему блокируется SQL-правами.
- Успешная запись LocationForm и команд остаётся непроверенной: текущий пользователь получает SQL-отказ триггера. Требуется повторная проверка под учётной записью с правами INSERT/UPDATE; права не изменялись.
- Три плотности и смена темы проверены. Полноценный reconnect после разрыва circuit, legacy runtime side-by-side и записывающие права не воспроизводились.
- Локальный IIS `/loc` подготовлен и проверен. Beta archive не создавался; Beta URI, linked servers и Beta-only права не проверялись. Текущий работающий Inventory на 5020 не останавливался.

## Запущенные приложения

- Locations `http://localhost:5021/Locations/Search` — L05 browser regression пройден; слушающий PID **15852**, фоновая задача `bash-xtun1yu3` без тайм-аута.
- IIS Locations `http://localhost:9080/loc/Locations/Search?id=55` — PathBase и пять списков проверены; приложение `/loc`, пул `Clay_Locations`, каталог `C:\WWWROOT_CLAYZOR\Locations`.
- Inventory на 5020 отвечал 401 на anonymous curl (Windows auth работает); процесс не менялся.

## Git и следующий шаг

Выполнены commit → push → merge с подтверждением удалённого `main`:

- Entities `00ad7bf`;
- Controls `3edb1d8`;
- DBSelect `dc6e711`;
- Inventory `f026163`;
- Tests `7a20f9f`;
- Menu.Queries `6243e46`;
- Locations `75a5f83`;
- суперпроект `dafd54d` (фиксация иконок и ссылки Locations).

Оба новых проекта зарегистрированы в `.gitmodules` как сабмодули, ссылки зафиксированы в суперпроекте. При интеграции удалённого main сохранены новые исправления меню/тестов, обновлены DALC `786fed7` и DBSelect `d199f50`, разрешены конфликты CSS и modify/delete меню. Локальные отчёты, отсутствовавшие в origin, возвращены без перезаписи; прежняя локальная версия handoff сохранена как `promts/_handoff/INVENTORY_NTF.local.md`.

L05 опубликован в модулях: Locations `6d07197`, Entities `d3f4af1`, Tests `70e252c`; удалённые main Entities/Tests слиты перед push. Суперпроект: фиксация `5998ccd`, merge `eaa84b0`; Controls обновлён до `cf311da`, Menu.Queries `3c10318`, Inventory `64561d1`. Конфликт ссылки Tests разрешён коммитом `70e252c`, содержащим обе ветки. Следующий шаг — проверить успешные записи под учётной записью с SQL-правами и socket return после появления тестовой розетки; Beta archive создавать только по команде. Не изменять БД и формат SQL-ошибок.
