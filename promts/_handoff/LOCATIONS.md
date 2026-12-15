# Locations — handoff

## Текущий этап

Выполнены L00–L04 и локальная приёмка L05 из `promts/Locations/00_README.md`: анализ legacy, каркас, Search, LocationForm, SocketForm, picker return, интеграционные исправления, реальные CRUD/DnD/reconnect. Выполнены платформенный аудит, Release-приёмка и централизованный пакет Locations по архитектуре 15.12.2026. Пакет установлен на IIS 9081 по команде владельца. Матрица — `promts/Locations/06_INTEGRATION_ACCEPTANCE.md`. Beta archive не запрошен, return розетки не имеет текущего вызывающего Clayzor.

## Реализовано

- `src/Kesco.App.Web.Locations`: .NET 10 Blazor Server, Negotiate, MudBlazor, общие темы/плотности/ошибки/черновики, Windows impersonation, DS_user, OutOfProcess web.config и `AspNetCoreHostingModel` в csproj, маршруты `/Locations/Search` и `.aspx`. Используются `AddClayDeployment`, `RequireConnection`, `UseClayStaticFiles`, единый `ClayAssetPath` с `ClayAssetHead`/`ClayAssetScripts`.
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
- После L05 по замечаниям: badge фильтра 12 px во всех плотностях не перехватывает клик; меню узла показывает `Закрыть`/`Открыть` с Lock/LockOpen; legacy-иконки и `Notebook(.Grayed).GIF`. Добавление розетки выполняется inline в статическом ClayGrid с Enter/Escape и возвратом фокуса; `+` доступен при любом числе записей; после успешного Add открывается следующая пустая строка. Кнопки inline и действия сохранённой строки компактные, секции не перекрываются. Статический paginator скрыт до 10 записей. `+` расположения использует выделенный узел, восстановленный через `FindById` после первичной загрузки/reload. DnD reorder/reparent работает через `LocationWriteData`; направление after учитывает следующего соседа/конец поддерева. Snapshot розетки обрабатывает NULL-примечание и суммарный affected rows триггера (>0). Перемещение рабочего места без розетки заранее отклоняется с понятным сообщением. Характеристики обновляют `Raw` текущего узла без reload.
- Inline-режим оставлен только для добавления розетки последней строкой; существующая запись открывается в отдельной `SocketForm` с перемещением. При смене узла пустой ввод отбрасывается, а несохранённый предлагает сохранить на прежнем узле, перейти без сохранения или продолжить редактирование. Предупреждения Locations закрываются пользователем.
- `ClayChanged` вынесен из заголовка Search в закреплённый footer правой области; прокручивается только содержимое. После территории добавлен отступ 8 px. Грид лиц виден только при `ТипыОфисов.Офис` и наличии записей.
- `SocketForm` использует общие поля с `ClayLabelPlacement.Left`; «Работает» и «Подключено» оформлены через `ClayField`, чекбокс выровнен с полем ввода. В return-режиме Search имеет явную кнопку «Выбрать» для текущего узла в дополнение к меню. Кнопка «Применить» работает по образцу Inventory через `CanSave`: доступна только при изменениях, сохраняет без закрытия, обновляет родителя и перечитывает исходный снимок; `IsModified` вручную не сбрасывается.
- Search переведён с прикладных `MudGrid/MudItem/MudPaper` на общий `ClayTreePanel` из Controls, как Users. Разделитель поддерживает pointer и клавиатуру без локального JS/CSS. Иконки дерева: Comfortable 16 px/gap 4, Compact 14/gap 3, ExtraCompact 12/gap 2. Inline-ячейки с `ClayTextBox` получают общий `padding-top: var(--clay-form-row-gap)`.
- Локальный IIS test instance: приложение `/loc` сайта `Clayzor`, пул `Clay_Locations`, каталог `C:\WWWROOT_CLAYZOR\Locations`; PathBase проверен в Chrome.
- Документация: `promts/Locations/*`, корневой AGENTS, docs/agents/project.md, AGENTS Inventory/Locations/Menu.Queries/Tree, Inventory docs/inventory-menu.md.

## Проверки

- `dotnet build Clayzor.sln --no-restore --nologo -clp:ErrorsOnly` после интеграции origin/main — успешно, 0 ошибок (157 warnings, включая ранее существующие NuGet/analyzers).
- Полный `dotnet test Clayzor.Lib.Web.Controls.Tests.csproj` после всех merge и обновления Inventory — **2625 passed, 0 failed, 1 skipped, всего 2626**, 56 s. Полная сборка решения — 0 ошибок. Финальная Release-проверка по новой архитектуре: `dotnet build Clayzor.sln -c Release` — 0 ошибок; `dotnet test ... -c Release --filter 'FullyQualifiedName!~Browser'` — **2630 passed, 0 failed, 0 skipped**. После перехода «Применить» к `CanSave` — 112 профильных Location-тестов.
- До зелёного прогона исправлены: дубликат `/` в справке, `;` внутри page source, Dapper record mapping, конфликт query id с tree filter, квалификация `Сотрудники.DefaultPrinter`; fixture EquipmentIns изолирован от нового реального URI.
- Browser Chrome с Windows auth:
  - `?id=4`: 6 корневых узлов, 4 видимых grid (сеть пуста и скрыта), корректный Location/Changed, нет общего сбоя загрузки.
  - `?id=6&socket=1`: выбрано `#9011 CLAY_TEST_NET / Room`; 2 розетки, 6 строк сети, 1 оборудование, всего 5 grid.
  - QuickSearch `Room2`: один узел, `(!)`, summary «Найдено: 1»; очистка вернула 6 узлов и убрала summary.
  - Mobile LocationForm 390×844 подтвердил исходное перекрытие «Отмены» действиями темы/справки. После перевода MainLayout на каскад `EntityFormActions` все кнопки видны и переносятся корректно.
  - SocketForm и мобильный layout 390×844 проверены. Изменение розетки отклонено SQL-триггером с сохранением ввода и полным SQL-errorbar. Успешная запись не подтверждена из-за прав.
  - Return показывает кнопки выбора неподключённой розетки; отсутствие реального ожидающего opener корректно обрабатывается сообщением, без ложного успеха.
  - `fn_БлижайшийПринтер` после исправления пользователем вызывается без ошибок и возвращает пусто при отсутствии принтера; Search не показывает SQL-errorbar.
  - Legacy-иконки дерева загружаются из локальных `styles` (`complete=true`, `naturalWidth>0`). После последней правки в Chrome: Comfortable — 16 px и gap 4 px при строке 32 px, Compact — 14 px и gap 3 px при строке 22 px, ExtraCompact — 12 px и gap 2 px при строке 22 px; `scrollHeight` строк равен видимой высоте, переполнения нет.
  - L05 Chrome: `id=0` показывает 34 узла без выбора и ошибок; чужой `returnOrigin` отклонён. `#55` содержит пять grid, 14 equipment links и 13 employee links. Меню 1010, Ctrl+F5, отключённый черновик и отсутствие множественных overlay проверены. Mobile 390×844: scrollWidth=390, снимок проверен. Тема `classic:light → classic:dark` применена, исходная восстановлена.
  - Повторная проверка замечаний: `elementFromPoint` badge возвращает кнопку фильтра; меню открытого/закрытого узла — `Закрыть`/`Открыть`. Inline Add: фокус name → работает → примечание → Сохранить; Escape отменяет и возвращает на `+`. Пагинатор при 0 записей скрыт. DnD дошёл до подтверждения reparent; после исправления выполнен реальный reorder «Выкса» после «Гатчина» без ошибок, затем исходный порядок восстановлен (L=5 и L=7). `SetRawValue` покрыт тестом, успешная запись характеристики не проверена из-за SQL-прав.
  - Ошибка reorder 4138 воспроизведена пользователем: `WITH (HOLDLOCK)` конфликтовал с locking hints `vwРасположения`. Hint удалён из `UPDATE_LocationOrder`. Тот же batch с Id=199, OldL=4901, NewL=4903 выполнен на SQL Server без 4138 и откачен; постоянных изменений нет. Добавлен regression `ReorderSql_DoesNotConflictWithViewLockHints`.
  - Финальная браузерная приёмка: badge 12 px и hit-filter во всех трёх плотностях; inline grid заканчивается выше чекбоксов, Save/Cancel 18×18 в одной строке. Реальная розетка K1 создана, следующая пустая строка открылась автоматически, Escape завершил режим; редактирование Notes и Delete успешны, тестовая запись очищена. `LocationForm` открылся с `parentid=199` без сохранения. Reorder снизу: «Коломна» встала после «Выкса» и перед «Гатчина»; исходные L=5/7/861 восстановлены. Для invalid WorkPlace=1 без розеток в текущей БД строк нет, правило проверено unit-тестами.
  - `#86` показывает fallback `#86 На починку` при пустом Path1; `+` доступен при существующей строке, открывает вторую inline-строку и возвращается после Escape без записи.
  - После первого inline-save: у новой и сохранённой строки действия 18×18 px, в одной строке, без текста и переполнения; тестовая K2 удалена.
  - Inline Add последней строкой, открытие `SocketForm` с «Переместить в» и все три решения при смене узла проверены в Chrome. «Сохранить» оставило `#86`, записало CLAY_TMP и открыло следующую последнюю строку; «Не сохранять и перейти» показало `#5001 Выкса`; «Продолжить редактирование» сохранило ввод. CLAY_TMP удалена, исходный список восстановлен. Закрытие предупреждения валидации подтверждено.
  - Footer `ClayChanged` совпадает с нижней границей правой области, прокручивается `locations-search-details-content`; отступ территории перед сотрудниками 8 px. Mobile 390 px: `scrollWidth=390`, footer после содержимого. Грид лиц отсутствует на неофисном `#86` и проверенных офисах без данных. Снимки desktop/mobile просмотрены.
  - Коды WorkPlace/Office и специальных расположений используют только общие enum Entities; числовых сравнений и прикладных enum не осталось. После замены Chrome подтвердил `service.gif` у Выксы и `House.gif` у Углича, загрузку характеристик и возврат на `#86`; 41 профильный тест и сборка Locations успешны.
  - SocketForm: подписи слева через опции общих компонентов, X чекбокса и поля розетки совпадают; снимок проверен. Расширенный поиск: «…» → «Расширенный поиск» → «Выкса» → «Выбрать» закрывает picker и возвращает «Выкса» в «Переместить в».
  - ClayTreePanel: `ArrowRight` увеличил панель 277,55 → 293,55 px, `Enter` восстановил размер; `aria-valuenow=27`. Mobile 390 px: separator скрыт, `scrollWidth=390`, footer совпадает с нижней границей. Снимок проверен. Inline Compact: `padding-top=4px`, добавление отменено без записи.
  - Получены fast-forward Controls `ea8e2d9`, Users `13f9d87`, Entities `7d79c4d`. После Entities сборка решения успешна, 0 ошибок; 41 профильный тест прошёл. Полный набор после Controls ранее: 2625 passed, 0 failed, 1 skipped.
  - Release Chrome: `clayTreePanel.js` HTTP 200, разделитель 277,29 → 293,29 px и сброс; REL_TMP создана последней строкой, следующая строка открылась, запись удалена. SocketForm имеет общие поля, X чекбокса/ввода совпадают, picker вернул «Выкса» без сохранения перемещения. Mobile 390 px: separator скрыт, `scrollWidth=390`, footer совпадает с нижней границей; снимок проверен.
  - Пакет `C:\ClayzorPackages\Locations-20261215-131222-074.zip`: 140 файлов, SHA-256 `69807FEECA765CC7CBA3D94D2CF0C109FC7DD25A96512C5FF60FD96A53D3ED3D`; DLL `60CA31709CC699F2E1451776A114F77E42BED1D475B78CE9037A71EEDA660BF0`. OutOfProcess/forwardWindowsAuthToken подтверждены, локальные URI/connections/keys/logs/duplicate Clay content отсутствуют. Styles r03 совпадает с исходным clay.css по SHA-256, отдельный пакет не нужен.
  - IIS 9081: пакет установлен по команде владельца; `Test-ClayIis.ps1` — 7 маршрутов HTTP 200, 48 ресурсов, SignalR для 3 приложений. «Применить» без изменений disabled, при вводе enabled, после сохранения снова disabled; форма остаётся открыта, исходное примечание восстановлено. Mobile SocketForm 390 px: `scrollWidth=390`.
  - Дополнительная записывающая приёмка: reparent «Коломна» → «Выкса» успешно записал Parent=5001; исходная иерархия и L=5/7/861 восстановлены. Характеристики «Арзамас» дали немедленную смену `service.gif → Store.gif → service.gif` без reload и SQL-ошибок. LocationForm: создан id=9020 с `Path0=CLAY_L05_TMP.Арзамас`, `Path1=Арзамас/CLAY_L05_TMP`, затем выполнены rename/close/open; запись удалена через существующее view. Создание потребовало начального Path0/Path1 из-за уникального индекса и существующего пустого Path0 у «На починку»; триггер остаётся финальным пересчётом. Reconnect после контролируемой остановки/запуска подтверждён интерактивным выбором `#5001`; overlay отсутствует.
  - Picker end-to-end: из новой `SocketForm` открыт Search, выбран «Арзамас», окно закрыто, значение возвращено в «Переместить в». Повторено после исправлений L05.
  - IIS `/loc`: `document.baseURI=http://localhost:9080/loc/`, 34 узла, пять grid, CSS/иконки и меню с PathBase загружаются без ошибок.
  - Release `win-x64` framework-dependent обновлён после всех правок. SHA-256 DLL `62BF2B93913F5B9FFE4895A34FD7B4F859CB652225866C3401B3025C2D4CED57`; локальная IIS-копия имеет тот же hash. IIS `/loc`: base PathBase, 117 узлов при фильтре, четыре grid, Comfortable badge 12 px и inline JS проверены без ошибок.
- `git diff --check` во всех затронутых существующих модулях — без ошибок; только предупреждения LF→CRLF.

## Известные ограничения

- `fn_БлижайшийПринтер` исправлен пользователем и проверен: SQL-ошибки нет, при отсутствии принтера возвращается пустое значение.
- Socket CRUD/MOVE/Delete и возврат расположения в реальный opener подтверждены. Возврат именно розетки не проверен: текущий Clayzor не содержит вызывающей формы для этого режима.
- Реальные записи LocationForm, характеристик, CRUD/DnD розеток и reconnect подтверждены; тестовые записи удалены, исходные данные восстановлены. Legacy runtime side-by-side не воспроизводился.
- IIS 9081 и общий пул обновлены только для Locations; соседние приложения проверены `Test-ClayIis.ps1`. Beta archive не создавался; Beta URI, linked servers и Beta-only права не проверялись.

## Запущенные приложения

- Locations `http://localhost:5021/Locations/Search?id=86` — Release-бинарники в Development с Static Web Assets; слушающий PID **8492**, фоновая задача `bash-o0f4tpkw` без тайм-аута.
- IIS Locations `http://localhost:9081/Locations/Locations/Search?id=86` — установлен пакет `20261215-131222-074`; сайт `Clayzor`, пул `ClayzorPlatform`, `C:\WWWROOT_CLAYZOR\Platform\apps\Locations`. PathBase, ресурсы, CRUD и SocketForm с «Применить» проверены.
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

Финальная серия исправлений опубликована: Locations `b934682`, компактные действия `34a345e`, добавление следующей розетки/fallback пути `1059348`, Controls `1591f17`, Entities `feee8f9`, Tests `2d4ebe6`; Entities/Tests дополнительно слиты с удалёнными main. Суперпроект: фиксация `1fc010e`, merge `feadcb0`, Inventory обновлён до `470ac42`. Release/IIS SHA-256 после добавления второй розетки и fallback пути `819470F5B7707FCB640CC90FE3EE500327DB9C15175B87F3F4A0E3706179238A`. Следующий шаг — проверить успешные записи под учётной записью с SQL-правами и socket return после появления тестовой розетки; Beta archive создавать только по команде. Не изменять БД и формат SQL-ошибок.

Текущая серия опубликована: Locations `50920b7` + merge `dcbf5f6`, Controls `3b04c9f`. После merge получены все сабмодули Clayzor; дополнительные версии Entities `7d79c4d`, Inventory `f613295`, Users `032d0b9`, Tests `ff249b9`. Все 11 сабмодулей совпадают с `origin/main` и чистые. Итоговый полный набор — **2625 passed, 0 failed, 1 skipped**, сборка решения — 0 ошибок.

Платформенный этап завершён и задокументирован: Locations `cc4a6ba` с «Применить» опубликован в `origin/main`. Пакет `20261215-131222-074` установлен на IIS 9081. Незакрытых изменений Locations по этому этапу нет; следующие проверки — Beta-only по команде владельца.
