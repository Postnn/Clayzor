# L05 — интеграция, picker return и приёмка

## Главное меню

- Inventory `URI_location_search=http://localhost:5021/Locations/Search` включает существующий пункт 1010; Beta URI задаётся отдельно при публикации.
- Locations должен показывать то же главное меню без ProjectReference на Inventory. Использовать отдельную сборку `Clayzor.Lib.Web.Menu.Queries`, зависящую от Controls/Entities/Settings, как legacy `Kesco.Lib.Web.Menu.Inventory.V4`; не копировать классы меню и не размещать их в Controls.
- Проверить вложенный IIS PathBase, абсолютные/относительные URI, disabled reasons и отсутствие `window.open`.

## Picker return

Реализовать server-validated контракт вызова из общего `ClaySelectAdvancedSearchService` для расположения и розетки. Сохранить `return`, `socket`, `workplace`, `id`, `idloc`; не принимать произвольный returnOrigin. Проверить 55/86 и `-1` по реальным данным до enum/ограничений. Возврат выполняется только после повторной проверки доступности записи и условий.

## Матрица окончательной сверки

Для каждой позиции `01_LEGACY_ANALYSIS.md` зафиксировать: legacy source line, Clayzor file, browser-сценарий, результат и отклонение. Отдельно проверить:

- root/пустое/закрытое расположение, длинный путь;
- default Closed=0 и forced query-фильтры;
- все семь характеристик и права;
- пять пустых/заполненных списков, sorting/paging и ссылки;
- printers/persons permission fallback;
- создание/переименование/закрытие/открытие;
- CRUD/MOVE розетки и return;
- Ctrl+F5, reconnect, отмена при отключённом черновике, справка/темы/плотности;
- desktop и 320–480 px, отсутствие множественных overlay и stale updates.

## Публикация

После зелёного полного набора собрать framework-dependent `Release -r win-x64`, проверить отсутствие чужих runtimes/logs/keys, обновить локальный test instance и подготовить Beta archive только по команде пользователя. Зафиксировать SHA артефакта, Git SHA и непроверенные Beta-only права/linked servers.
