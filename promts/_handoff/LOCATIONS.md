# Locations — handoff

## Текущий этап

Выполнены L00–L03 из `promts/Locations/00_README.md`: анализ legacy, каркас, read-only Search и LocationForm с командами расположения. Следующий этап — L04 `promts/Locations/05_SOCKET_FORM.md`: SocketForm и сервисные команды розеток. Picker return, полная legacy-сверка и публикация остаются в L05.

## Реализовано

- `src/Kesco.App.Web.Locations`: .NET 10 Blazor Server, Negotiate, MudBlazor, общие темы/плотности/ошибки/черновики, Windows impersonation, DS_user, OutOfProcess web.config, маршруты `/Locations/Search` и `.aspx`.
- Search по образцу `TerritorialEntitySearch`: внешний QuickSearch/Filter/Clear/Refresh toolbar, summary, серверный полный COUNT и до 100 совпадений, пометки, один путь и selected в `InvLocTreeState`, id/idloc и socket resolution, пиктограммы Office/WorkPlace/Employees.
- Правая панель: Location header/Changed, read-only характеристики и территория, ближайший принтер, пять ClayGrid (розетки, сеть, сотрудники, оборудование, лица). Сеть скрыта при пустом результате. Серверная сортировка/пагинация ROW_NUMBER с whitelist; размеры 100/60/100/50/100.
- `Clayzor.Lib.Entities/Locations` и region Locations Search в `SQLQueries.cs`: модели, state JSON, дерево и связанные запросы. Схема БД не менялась.
- L03: `LocationWriteData` реализует создание/переименование с snapshot и уникальностью, close/open, WorkPlace, Office и территорию через транзакции и legacy views. Права не дублируются в приложении — их применяют SQL-триггеры.
- `LocationForm`: `ClayEntityForm`, обязательное название до 50, путь родителя, Changed, отмена без сохранения, refresh родителя. Search имеет Add/Edit/Close/Open, интерактивные характеристики и ClaySelect территории с расширенным поиском Inventory.
- Черновик глобально отключён в Locations; общая реализация пригодна для включения. `DraftKeyEndpoint` перенесён из Inventory в Controls и используется обоими приложениями без прикладных копий.
- `ClayTreeView.SelectNodeAsync` для пользовательского NodeTemplate со штатным выделением/state/callback.
- Общие layout/menu/master-detail/tree-стили перенесены из Inventory app.css в Controls clay.css; специфика Locations осталась в его app.css.
- По образцу legacy Menu.Inventory.V4 создана отдельная RCL `src/Clayzor.Lib.Web.Menu.Queries`. В неё перенесены `ClayInventoryMainMenu`, URL-композиция и `ClayInventoryFormHelp`; Controls от неё не зависит. Прикладная обёртка меню удалена, справка определяется автоматически по URL.
- Inventory использует общий компонент напрямую; `URI_location_search=http://localhost:5021/Locations/Search` включает существующий пункт 1010. Проекты добавлены в `Clayzor.sln`.
- Документация: `promts/Locations/*`, корневой AGENTS, docs/agents/project.md, AGENTS Inventory/Locations/Menu.Queries/Tree, Inventory docs/inventory-menu.md.

## Проверки

- `dotnet build Clayzor.sln --no-restore --nologo -clp:ErrorsOnly` после интеграции origin/main — успешно, 0 ошибок (157 warnings, включая ранее существующие NuGet/analyzers).
- Полный `dotnet test Clayzor.Lib.Web.Controls.Tests.csproj` после L03 — **2559 passed, 0 failed, 1 skipped, всего 2560**, 56 s.
- До зелёного прогона исправлены: дубликат `/` в справке, `;` внутри page source, Dapper record mapping, конфликт query id с tree filter, квалификация `Сотрудники.DefaultPrinter`; fixture EquipmentIns изолирован от нового реального URI.
- Browser Chrome с Windows auth:
  - `?id=4`: 6 корневых узлов, 4 видимых grid (сеть пуста и скрыта), корректный Location/Changed, нет общего сбоя загрузки.
  - `?id=6&socket=1`: выбрано `#9011 CLAY_TEST_NET / Room`; 2 розетки, 6 строк сети, 1 оборудование, всего 5 grid.
  - QuickSearch `Room2`: один узел, `(!)`, summary «Найдено: 1»; очистка вернула 6 узлов и убрала summary.
  - Mobile LocationForm 390×844 подтвердил исходное перекрытие «Отмены» действиями темы/справки. После перевода MainLayout на каскад `EntityFormActions` все кнопки видны и переносятся корректно.
  - Реальный INSERT/UPDATE отклонён SQL-триггером «У Вас нет прав для изменения данного расположения»; ввод сохранён, полный SQL-errorbar показан. Успешная запись не подтверждена из-за прав текущего пользователя.
- `git diff --check` во всех затронутых существующих модулях — без ошибок; только предупреждения LF→CRLF.

## Известные ограничения

- `fn_БлижайшийПринтер` исправляет пользователь; приложение не обходит его. Секция принтера изолирована, чтобы ошибка не блокировала Search; общий ClayErrorBar показывает ошибку с полными деталями.
- Socket CRUD/MOVE/Delete и picker return не реализованы и не имитируются.
- Успешная запись LocationForm и команд остаётся непроверенной: текущий пользователь получает SQL-отказ триггера. Требуется повторная проверка под учётной записью с правами INSERT/UPDATE; права не изменялись.
- Отдельные сценарии всех трёх плотностей и тёмной темы, legacy runtime side-by-side и записывающие права ещё не проверялись; они относятся к следующим этапам.
- Beta/IIS Locations и Beta archive не подготовлялись. Текущий работающий Inventory на 5020 не останавливался.

## Запущенные приложения

- Locations `http://localhost:5021/Locations/LocationForm?id=4` — форма и мобильный toolbar проверены; слушающий PID **15680**, фоновая задача `bash-8ws26cux`.
- Inventory на 5020 отвечал 401 на anonymous curl (Windows auth работает); процесс не менялся.

## Git и следующий шаг

Выполнены commit → push → merge с подтверждением удалённого `main`:

- Entities `2566fbe`;
- Controls `3edb1d8`;
- DBSelect `4e7644c`;
- Inventory `f026163`;
- Tests `18a753a`;
- Menu.Queries `90ea220`;
- Locations `61f2b72`;
- суперпроект `7908a5b345b812e154fa10af0c791ac5be2bc46d`.

Оба новых проекта зарегистрированы в `.gitmodules` как сабмодули, ссылки зафиксированы в суперпроекте. При интеграции удалённого main сохранены новые исправления меню/тестов, обновлены DALC `786fed7` и DBSelect `d199f50`, разрешены конфликты CSS и modify/delete меню. Локальные отчёты, отсутствовавшие в origin, возвращены без перезаписи; прежняя локальная версия handoff сохранена как `promts/_handoff/INVENTORY_NTF.local.md`.

Следующий шаг — L03 `promts/Locations/04_LOCATION_FORM.md`: characterization записывающих сценариев, затем LocationForm и команды Search. Не изменять БД и формат SQL-ошибок.
