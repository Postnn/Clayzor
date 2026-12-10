# Locations — handoff

## Текущий этап

Выполнены L00–L02 из `promts/Locations/00_README.md`: анализ legacy, пошаговые промты, каркас `Kesco.App.Web.Locations` на 5021 и read-only вертикальный срез legacy `Search.aspx`.

Следующий этап — L03 `promts/Locations/04_LOCATION_FORM.md`: создание/переименование, закрытие/открытие, характеристики и территория с записью и свежими правами. L04 затем реализует SocketForm. Picker return, полная legacy-сверка и публикация остаются в L05.

## Реализовано

- `src/Kesco.App.Web.Locations`: .NET 10 Blazor Server, Negotiate, MudBlazor, общие темы/плотности/ошибки/черновики, Windows impersonation, DS_user, OutOfProcess web.config, маршруты `/Locations/Search` и `.aspx`.
- Search по образцу `TerritorialEntitySearch`: внешний QuickSearch/Filter/Clear/Refresh toolbar, summary, серверный полный COUNT и до 100 совпадений, пометки, один путь и selected в `InvLocTreeState`, id/idloc и socket resolution, пиктограммы Office/WorkPlace/Employees.
- Правая панель: Location header/Changed, read-only характеристики и территория, ближайший принтер, пять ClayGrid (розетки, сеть, сотрудники, оборудование, лица). Сеть скрыта при пустом результате. Серверная сортировка/пагинация ROW_NUMBER с whitelist; размеры 100/60/100/50/100.
- `Clayzor.Lib.Entities/Locations` и region Locations Search в `SQLQueries.cs`: модели, state JSON, дерево и связанные запросы. Схема БД не менялась.
- `ClayTreeView.SelectNodeAsync` для пользовательского NodeTemplate со штатным выделением/state/callback.
- Общие layout/menu/master-detail/tree-стили перенесены из Inventory app.css в Controls clay.css; специфика Locations осталась в его app.css.
- По образцу legacy Menu.Inventory.V4 создана отдельная RCL `src/Clayzor.Lib.Web.Menu.Queries`. В неё перенесены `ClayInventoryMainMenu`, URL-композиция и `ClayInventoryFormHelp`; Controls от неё не зависит. Прикладная обёртка меню удалена, справка определяется автоматически по URL.
- Inventory использует общий компонент напрямую; `URI_location_search=http://localhost:5021/Locations/Search` включает существующий пункт 1010. Проекты добавлены в `Clayzor.sln`.
- Документация: `promts/Locations/*`, корневой AGENTS, docs/agents/project.md, AGENTS Inventory/Locations/Menu.Queries/Tree, Inventory docs/inventory-menu.md.

## Проверки

- `dotnet build Clayzor.sln --no-restore --nologo -clp:ErrorsOnly` после интеграции origin/main — успешно, 0 ошибок (157 warnings, включая ранее существующие NuGet/analyzers).
- Полный `dotnet test Clayzor.Lib.Web.Controls.Tests.csproj` после интеграции — **2553 passed, 0 failed, 1 skipped, всего 2554**, 58 s.
- До зелёного прогона исправлены: дубликат `/` в справке, `;` внутри page source, Dapper record mapping, конфликт query id с tree filter, квалификация `Сотрудники.DefaultPrinter`; fixture EquipmentIns изолирован от нового реального URI.
- Browser Chrome с Windows auth:
  - `?id=4`: 6 корневых узлов, 4 видимых grid (сеть пуста и скрыта), корректный Location/Changed, нет общего сбоя загрузки.
  - `?id=6&socket=1`: выбрано `#9011 CLAY_TEST_NET / Room`; 2 розетки, 6 строк сети, 1 оборудование, всего 5 grid.
  - QuickSearch `Room2`: один узел, `(!)`, summary «Найдено: 1»; очистка вернула 6 узлов и убрала summary.
  - Desktop 1440×1000 и mobile 390×844: master/detail перестраивается, гриды имеют внутреннюю горизонтальную прокрутку. Снимки проверены и затем удалены как временные.
- `git diff --check` во всех затронутых существующих модулях — без ошибок; только предупреждения LF→CRLF.

## Известные ограничения

- Существующая `dbo.fn_БлижайшийПринтер` на локальной БД обращается к отсутствующему `vwПринтерыРабочие`. Это подтверждено тем же SQL, что использует legacy. Объект БД не менялся. Секция принтера изолирована, чтобы ошибка не блокировала Search; общий ClayErrorBar показывает ошибку с полными деталями.
- Search пока read-only. Add/Edit/Close/Open расположения, изменение характеристик/территории, Socket CRUD/MOVE/Delete и picker return не реализованы и не имитируются.
- Отдельные сценарии всех трёх плотностей и тёмной темы, legacy runtime side-by-side и записывающие права ещё не проверялись; они относятся к следующим этапам.
- Beta/IIS Locations и Beta archive не подготовлялись. Текущий работающий Inventory на 5020 не останавливался.

## Запущенные приложения

- Locations `http://localhost:5021/Locations/Search?id=6&socket=1` — итоговый browser smoke на опубликованном main пройден; слушающий PID **15144**, фоновая задача `bash-lscdfqim`.
- Inventory на 5020 отвечал 401 на anonymous curl (Windows auth работает); процесс не менялся.

## Git и следующий шаг

Выполнены commit → push → merge с подтверждением удалённого `main`:

- Entities `96db6a7285e9880b07fd7c4e80804419c493f60c`;
- Controls `45dbb5917e5a9ad0595f8c762aaf217266784d8e`;
- Inventory `0212cdef8577d20359e5ecd8670bd30e502cf903`;
- Tests `a6cb18ae539c8f4f8f0f81f4a56d7a0e7c942fcd`;
- Menu.Queries `172f0b4cc14d7fb73f1f25abe57c4fe796da733b` (новый публичный репозиторий);
- Locations `d3f9dfe20140bc27f7d8fb015d08ba2526d5d4a6` (новый публичный репозиторий);
- суперпроект `7908a5b345b812e154fa10af0c791ac5be2bc46d`.

Оба новых проекта зарегистрированы в `.gitmodules` как сабмодули, ссылки зафиксированы в суперпроекте. При интеграции удалённого main сохранены новые исправления меню/тестов, обновлены DALC `786fed7` и DBSelect `d199f50`, разрешены конфликты CSS и modify/delete меню. Локальные отчёты, отсутствовавшие в origin, возвращены без перезаписи; прежняя локальная версия handoff сохранена как `promts/_handoff/INVENTORY_NTF.local.md`.

Следующий шаг — L03 `promts/Locations/04_LOCATION_FORM.md`: characterization записывающих сценариев, затем LocationForm и команды Search. Не изменять БД и формат SQL-ошибок.
