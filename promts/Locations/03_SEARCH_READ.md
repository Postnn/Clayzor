# L02 — Search: дерево и чтение расположения

## Задача

Реализовать `/Locations/Search` и `/Locations/Search.aspx` как первый вертикальный срез legacy `Search.aspx`. Сначала повторить UX `TerritorialEntitySearch`, затем добавить Locations-поля и секции. Только чтение; записывающие действия относятся к L03/L04.

## Дерево

- Взять за основу внешнюю панель территорий: заголовок «Расположения», QuickSearch, Filter+badge, Clear, Refresh и summary.
- SQL source в Entities возвращает Id/Text/ParentId/L/R, путь, WorkPlace, Office, Closed, EmployeeCount, OrganizedWorkplace, ChangedBy/At и HasChildren.
- `ParentId=0` — корень; order `L`; default Closed=0.
- Total фильтра — полный COUNT, выборка максимум 100; предки не считаются совпадениями.
- State `InvLocTreeState`: якорь и selected, round-trip JSON совместим по форме с TerritoryViewState.
- `id`, `idloc`, `socket=1` выбирают начальный узел; цепочка предков читается сервером.
- NodeTemplate: пиктограммы Office/WorkPlace/Organized/Employees; серый Closed; рабочие сотрудники — tooltip by demand.
- Фильтры: код, расположение, путь, WorkPlace, офис, изменил, изменено, закрыто. Розетка/примечание добавляются через AdditionalTable только после параметризованного EXISTS, без строковой подстановки.

## Правая панель

Для выбранного ID загрузить расположение, Changed, ближайший принтер, территорию read-only и пять `ClayGrid` с колонками/порядком из `01_LEGACY_ANALYSIS.md`. Сеть скрыта при пустом результате. Для id=0 очистить всё. Показать характеристики как read-only состояния; переключение появится в L03.

Все сортировки и пагинация выполняются SQL Server через `ROW_NUMBER`; белые списки колонок обязательны. Размеры страниц 100/60/100/50/100. Не использовать N+1 для ссылок. Даты выводить через `ClayLocalTime`/`ClayChanged`.

Ссылки на телефон, сеть, сотрудника, оборудование и расположение принтера строятся из конфигурации; открытие карточек через `ClayFormWindowService`. Отсутствующий URI — явное предупреждение, не битая ссылка.

## Тесты

- Routes: приоритет id/idloc, socket resolution input, недопустимые и отрицательные ID, workplace tokens.
- ViewState: пусто, повреждённый JSON, anchor/selected, round-trip.
- SQL builder: deterministic default order, whitelist sort, ROW_NUMBER bounds, ни одного OFFSET/FETCH.
- Mapping: DBNull/null, Closed и WorkPlace; отсутствие прав на расположения лиц даёт пустой набор без ошибки.

## Приёмка

- Выбор каждого узла обновляет все секции без повторной первичной загрузки всей страницы.
- QuickSearch и Filter показывают те же marks/summary, что территории; очистка восстанавливает прежний режим.
- `?id=4`, `?idloc=4` и валидный socket-сценарий восстанавливают путь и детали.
- Browser desktop + 320–480 px; три плотности, светлая/тёмная темы, Ctrl+F5.
- Все тесты и сборка решения зелёные; обновлён handoff.
