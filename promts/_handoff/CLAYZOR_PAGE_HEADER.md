## 16.12.2026 — единые заголовки основных страниц
В Controls добавлен ClayPageHeader.razor и общая разметка полосы в wwwroot/css/clay.css. Эталон Locations, заголовок h1 со стилем Typo.h5 и clay-page-title mt-2 mb-3. Верхняя группа действий справа, поиск переносится в левой части. В Menu.Queries изменён ClayInventoryMainMenu.razor для загрузки и пустого меню. Locations/Search, Users/Search, Resources/Home и Inventory/Home с пятью страницами меню используют общий заголовок. В Inventory динамическое имя приходит от TitleChanged, учтён hidetitle. Убраны локальные стили заголовка Users. Правило внесено в AGENTS.md. ClayTree и ClayGrid в рамках этой задачи не менялись.
Release 2718/2718 без Browser, затем 24/24 вместе с двумя новыми ClayPageHeaderTests. CSS, HTTP 200 и один h1 проверены на 5020/?id=1001, 5022/search и 5023/Search.aspx. При hidetitle=1 название убирается. PID соответственно 6816, 17920, 1884. На 5021 прежний процесс Locations 16096 не трогали, новая версия собрана изолированно. Визуальная проверка пользователем. Нет Git-коммитов и публикации IIS.

## Уточнение компоновки без меню
При отсутствии меню заголовок и оформление находятся в одной полосе. Между ними располагаются команды, которые могут переноситься. Отдельная строка названия используется только при наличии меню. Проверены актуальные ClayPageHeader, clay.css, AGENTS.md. Перезапущены локальные экземпляры Debug на 5020, 5022, 5023. HTTP 200 и разметка проверены также для hidemenu=1 и hidetitle=1. Профильная проверка Release 24/24. Без браузера и публикации IIS.

## Общая форма поиска
ClaySearchPage подключена в Users, Resources, Locations, Inventory (главная, территории и типы оборудования). Общая высота, поиск, перенос флажков, выдача, отступы и область множественного выбора находятся в Controls/wwwroot/css/clay.css. Пример использования и перечень классов закреплены в AGENTS.md. ClayTree и ClayGrid для этого не изменялись.

## Выпуск 20261216-enter
По поручению владельца изменён только запуск быстрого поиска в ClayTreeQuickSearch для Locations, Users и территорий Inventory. Ввод не фильтрует до Enter, крестик очищает поле. В Resources сохранён существующий поиск по Enter. В CSS оставлены совместимые имена прежней разметки Users. После исправления синхронизации клика с рендером в UsersSearchTests и возврата идентификаторов мультивыбора прошли 2723/2723 теста Release без Browser. Пересобраны локальные Inventory, Users, Resources. Внешний экземпляр Locations не перезапускался.
- src/Clayzor.Lib.Entities — 191bc674f863277e03e4eb9aaec689f83a65e8f3
- src/Clayzor.Lib.Web.Controls — f1a01a3c8831803948efcaf1469f443313dacf3d
- src/Clayzor.Lib.Web.DBSelect — 6bd25de3117b0712f73bf31f837019c8c366725e
- src/Clayzor.Lib.Web.Menu.Queries — 618fc1ccd1dcc800accf7e4daf7180ae33dd7150
- src/Kesco.App.Web.Inventory — 00a873fa50e9eff5f5bf0bb3a9c73d69d02453d3
- src/Kesco.App.Web.Locations — c8b629f9ac50715d7dfbe57195c9b22961e8aa17
- src/Kesco.App.Web.Resources — 130423c1d6a8f9db170cbdfd3f627ea032ee5524
- src/Kesco.App.Web.Users — 29ebe45229838d63210bb80ceec066d672b96b70
- tests/Clayzor.Lib.Web.Controls.Tests — 1675fa65eab33816014767176b3c9756758f443f

## Дополнение к выпуску — поиск внутри панели сотрудников
В Users поиск по ФИО и телефону вместе с флажком расположен в одной рамке с выдачей. Общий стиль clay-search-panel выравнивает верхнюю строку с поиском в дереве, отступ сверху 12 px. В шапке только название и действия. В тесте Resources сброс фильтра ожидает завершения предыдущего запроса. Прогон без Browser — 2723/2723. Проверка последней корректировки отступа по разметке и CSS, браузер не запускался.
