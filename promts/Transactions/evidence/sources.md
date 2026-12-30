# Версии и границы доказательств

Срез подготовки от 30 декабря 2026 года. Исследованы исходники, метаданные Git и опубликованные правила. Сборка с закрытыми настройками, исполнение Web Forms, личность пользователя, содержимое БД, активные отчёты, обратные вызовы и запуск мигрированного приложения относятся к проверкам исполнителя. Рабочие данные и секреты в пакет не включены. Кириллические литералы местами представлены через ошибочное отображение Windows-1251. Для анализа восстановлены подписи при сохранении нумерации строк без изменения репозиториев источников.

## Источники сценариев

| Путь | Что сверять |
|---|---|
| [KescoDev / Transactions](https://github.com/KescoDev/Kesco.App.Web.Transactions/tree/a47db71e1bf496acf094d62280206ffacaf1df40/Transactions) | Оба корня с разметкой и code-behind, menu.ascx, Global, transactions.csproj, Web.config в части колонок, обработчиков и extendedQuery |
| [Грид и SQL](https://github.com/KescoDev/Kesco.App.Web.Transactions/blob/a47db71e1bf496acf094d62280206ffacaf1df40/Transactions/dgSearch.aspx.cs#L105-L474) | Сравнить makeFilter, loadDG, doGroup и ItemTemplate. Не использовать альтернативный makeFilter1 как рабочий |
| [Настройки колонок](https://github.com/KescoDev/Kesco.App.Web.Transactions/blob/a47db71e1bf496acf094d62280206ffacaf1df40/Transactions/dgColumns.aspx), [расширенный запрос](https://github.com/KescoDev/Kesco.App.Web.Transactions/blob/a47db71e1bf496acf094d62280206ffacaf1df40/Transactions/filter/extendedQuery.aspx), [выписка](https://github.com/KescoDev/Kesco.App.Web.Transactions/blob/a47db71e1bf496acf094d62280206ffacaf1df40/Transactions/extraction.aspx.cs) | Подтверждение и отмена, профиль, вызовы ASMX, отчёт и открытие порядка |
| [Styles / script.js](https://github.com/KescoDev/Styles/blob/fddc5a2157cf906402c50731e84cfa537abd7dba/script.js#L311-L512) | Внешний пример загрузки настроек и CLID. Не закреплён в Transactions, проверить версию, которую действительно отдаёт сервер |
| [Базовая библиотека V3](https://github.com/KescoDev/_V3_Kesco.Lib.Web.DataObjectModel/tree/7eea23da74bf34b7e7beece5dff3e902105fb551/Web/V3) | Инициализация EntityPage, Page, возврат, выбор документа и контекст |
| [Модель операций](https://github.com/KescoDev/_V3_Kesco.Lib.Web.DataObjectModel/tree/7eea23da74bf34b7e7beece5dff3e902105fb551/Business/V2/Transactions) и [конкретные документы](https://github.com/KescoDev/_V3_Kesco.Lib.Web.DataObjectModel/tree/7eea23da74bf34b7e7beece5dff3e902105fb551/Business/V2/Docs/DomainObjects) | Свойства и маппинг, конвертация, CRUD, фабрика, отличия переопределений FillTransaction, промежуточные сохранения |
| [Типы документов](https://github.com/KescoDev/_V3_Kesco.Lib.Web.DocTypes/blob/3fde12496ef8d5e4fcae6473b62426ff40ab2b81/DocType.cs) и [условия DBManager](https://github.com/KescoDev/_V3_Kesco.Lib.Web.DBManager/blob/4ed299156ff5f62213e298223bce3d492fc54346/FilterOptions/FOpt.cs#L215-L236) | Числовые ключи сопоставить с БД и перечислениями. Условия по сторонам проверять в подборах обеих форм |
| [Payments / f2259](https://github.com/KescoDev/Kesco.App.Web.Docs.Payments/blob/a8ce250606187e669a6e2eb1122e328ee911c3bd/Payments/f2259.aspx.cs#L171-L190) | Выбор плательщика комиссии. Проверяй также PayPage и связанные входы 2066/2259/2339. Это источник контракта, наличие прямого вызова finop из каждой формы не установлено |
| [Правила координации #153](https://github.com/Postnn/Clayzor/issues/153) и [пример SZ #172](https://github.com/Postnn/Clayzor/issues/172) | Одна цель, зависимости и единая сдача. Порядок Kimi сопоставлен с [#174](https://github.com/Postnn/Clayzor/issues/174) |

## Целевой срез

[Clayzor / kimi](https://github.com/Postnn/Clayzor/tree/0c91a3e469a11d08c946b512c140a6a6ce7228ad) — база подготовки пакета. В самом приложении используй версию, совместимую с актуальным составом после интеграции.

| Модуль | Gitlink в kimi |
|---|---|
| [src/Clayzor.Lib.Entities](https://github.com/Postnn/Clayzor.Lib.Entities/tree/a4a0ffd5f6dfae114d25383d78fd6662978cfaaf) | `a4a0ffd5f6dfae114d25383d78fd6662978cfaaf` |
| [src/Clayzor.Lib.Web.Controls](https://github.com/Postnn/Clayzor.Lib.Web.Controls/tree/9294d66b87ef485796c64804da050faa3f540287) | `9294d66b87ef485796c64804da050faa3f540287` |
| [src/Clayzor.Lib.Web.DBSelect](https://github.com/Postnn/Clayzor.Lib.Web.DBSelect/tree/ffc1767dd5c5abb621b1358ad46fd4554078fe9e) | `ffc1767dd5c5abb621b1358ad46fd4554078fe9e` |
| [src/Kesco.App.Web.BProjects](https://github.com/Postnn/Kesco.App.Web.BProjects/tree/bfb884e5740b4c58f671a77cc46c20ea2e8f019c) | `bfb884e5740b4c58f671a77cc46c20ea2e8f019c` |
| [src/Kesco.App.Web.Inventory](https://github.com/Postnn/Kesco.App.Web.Inventory/tree/568156baea0e8c91e18f3f43ca1003810d958151) | `568156baea0e8c91e18f3f43ca1003810d958151` |
| [src/Kesco.App.Web.Persons](https://github.com/Postnn/Kesco.App.Web.Persons/tree/b2ad00d6cba6a1ba8bd1ebab79c188277e0a1fd8) | `b2ad00d6cba6a1ba8bd1ebab79c188277e0a1fd8` |
| [src/Kesco.App.Web.Stores](https://github.com/Postnn/Kesco.App.Web.Stores/tree/78137746d8797679697d6765af4fc85b7ee0bbc1) | `78137746d8797679697d6765af4fc85b7ee0bbc1` |
| [src/Kesco.App.Web.Users](https://github.com/Postnn/Kesco.App.Web.Users/tree/caae137413d75d86fb653188a51da8497bfb62e9) | `caae137413d75d86fb653188a51da8497bfb62e9` |
| [tests/Clayzor.Lib.Web.Controls.Tests](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/tree/afd62766706086f71d063e8edbc2caf7ac6173bf) | `afd62766706086f71d063e8edbc2caf7ac6173bf` |
| [tools/Clayzor.Launcher](https://github.com/Postnn/Clayzor.Launcher/tree/e0fc36e940b752047db1511a9f226719fea671b3) | `e0fc36e940b752047db1511a9f226719fea671b3` |

Для сопоставления использованы [main](https://github.com/Postnn/Clayzor/tree/f5b083306fd94d828ce2b575eb02add924a0c577), [пример SZ](https://github.com/Postnn/Kesco.App.Web.Docs.SZ/tree/c7579a199f5a2d81d9e1aaca306308a401a9deb2), [Stores](https://github.com/Postnn/Kesco.App.Web.Stores/tree/582ca2159800c131b4ac67d18686a2aae10942e8), [Controls](https://github.com/Postnn/Clayzor.Lib.Web.Controls/tree/2900fb2b7eb504fa60ee4dde3b39cc94d600d229), [DBSelect](https://github.com/Postnn/Clayzor.Lib.Web.DBSelect/tree/cdf357d70a2afa671412ecfeb93ab80de240a7cb). На срезе kimi нет gitlink SZ. У Stores различается launchSettings.json. У Controls изменялся, в частности, код документов. Реализация фильтра и грида на этих двух срезах совпала по Git-объектам. Сверяй конкретные версии на старте и повторяй затронутые проверки при изменении.
