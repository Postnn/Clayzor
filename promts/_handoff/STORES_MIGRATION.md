# Stores — начало миграции, 21.12.2026

Рабочий пакет promts/Stores_Clayzor_Migration из BETA/Stores_Clayzor_Migration.zip. V4 ef702c1, локальный Clayzor b521cbf. Регистрация stores.search и входов в разработке в основном launcher.json. Действующий Debug на 5026 PID 10832 под Launcher, без IIS, gitlink и удалённого репозитория. Приложение в src/Kesco.App.Web.Stores добавлено в Clayzor.sln. Entities/SQLQueries.cs и Stores/StoreDirectoryRow.cs, тестовый csproj и StoreEntryTests.cs. Результаты и открытые вопросы в evidence/S01.md–S03.md. Release 0 ошибок, 31 профильная проверка успешно. Обнаруженный вывод литерала _text устранён. Непустую выдачу на DS_person подтвердить нельзя — vwСклады для текущего подключения вернуло 0. Не выполнялись записи данных. Дальше завершить S03, S04 и сверить ограничения с V4. Не публиковать изменения тестов со ссылкой на новый модуль до регистрации сабмодуля.

## 21.12.2026 — продолжение S03, RUNNING
main 8228866, V4 ef702c1. Gitlink совпадают с HEAD модулей Entities 423d63a, тесты 485023b, Launcher d787284. Исходные локальные изменения сохранены. Изменены src/Kesco.App.Web.Stores/Services/StoreParameters.cs и tests/Clayzor.Lib.Web.Controls.Tests/StoreEntryTests.cs, разбор selected для StoreOrder и 17 успешных проверок, команды и ограничения в evidence/S03.md. Коммитов нет.
PID 10832 принадлежит приложению Kesco.App.Web.Stores по имени процесса. Launcher status --json отказал в подтверждении пользователя Windows, вход не повторяли. Владелец, порт 5026 и текущая версия не подтверждены. Запусков и остановок не было. Проверка стенда BLOCKED. verify.py успешен, общий check.py audit ожидает отсутствующий Interfaces.csv. Записей в БД нет.
Далее S03 — сверить применимость режимов и транспорт выбора с V4, D1 на смешанном URL, подтвердить сотрудника и адреса до S04. Выделение в таблице StoreOrder остаётся будущей проверкой.

## 21.12.2026 — S03, режимы возврата
Разрешённый повтор Launcher status --json под devadmin успешен. Основная копия, PID 10832, порт 5026, owned=true, Debug stale. Не перезапускали. В Services/StoreParameters.cs и StoreSearchEntry.cs добавлены режимы возврата и контекст досье. StoreEntryTests.cs — 27/27 Release, команда в evidence/S03.md. Checks и Progress обновлены. S03 RUNNING. Дальше применимость и происхождение фильтров, D1, проверка актуальной сборки и личности сотрудника. Отправка отсутствует. Коммитов и записей в БД нет.

## 21.12.2026 — Launcher и продолжение S03
Launcher PR 3 (9937f92 → main 9f6eca3), суперпроект PR 137 (58f4867 → main c125b7b). В чистой копии подтверждены gitlink и SHA256 EXE. Локальная регистрация Stores в launcher.json сохранена вне коммита. После замены EXE основной Launcher показывает Stores 5026 PID 10832 external, owned=false, freshness unknown. Не останавливать. Users и Resources тоже были external после замены. Stores не перезапускался.
S03 RUNNING. Services/StoreParameters.cs, Services/StoreSearchEntry.cs, StoreEntryTests.cs — пустой прямой ключ поиска подавляет подсказку, лимит типов до удаления дублей. 30/30 Release на фикстуре. Команды и TRX в evidence/S03.md и evidence/S03-search. Проверки S03-02/03 остаются IMPLEMENTED. Далее сверить применимость фильтров старого и нового семейства, проверить актуальную версию, сотрудника и непустую выдачу на изолированном экземпляре перед S04. Изменения Stores локальны, без Git и записи в БД.

## 21.12.2026 — публикация исходников S03
По отдельному поручению создан публичный Postnn/Kesco.App.Web.Stores и подключён сабмодулем. Слиты Stores #1 14dbcd6, Entities #38 45c0031, Controls.Tests #78 986d3d4, Launcher #4 6e1894d, Clayzor #139 81fc4fe. Проверены удалённые main. Чистая копия PR e14c650 с закреплёнными модулями: dotnet build Clayzor.sln -c Release -m:4 — 344 предупреждения, ошибок 0. dotnet test tests/Clayzor.Lib.Web.Controls.Tests -c Release --no-build --filter FullyQualifiedName~StoreEntryTests — 30 из 30. Шесть файлов и ссылок PR совпали с merge. Локальный пакет миграции и TRX не опубликованы. IIS не менялся, приложений не перезапускали. S03 RUNNING, дальнейшие проверки из предыдущей записи сохраняются.

## 22.12.2026 — исправления действующего Stores/Search вне миграции

Ветка `fix/stores-search-pagination-20261222`. [Stores #2](https://github.com/Postnn/Kesco.App.Web.Stores/pull/2) — c9856038dcb78561c5b16fccb048a962b39aed5c, Components/Pages/Search.razor. [Controls.Tests #80](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/pull/80) — f5e6b7a4abd793cc688e74258a51cd052d386f49, StoreSearchFormTests.cs. Оба PR в режиме Draft.

Исправлены восстановление первой страницы при сокращении выдачи (P1-02), согласование размера страницы и строк при 50 → 20 → 10 (P2-01), отображение длинных ограничений (P2-03), подсказка заполненного поля (P2-04) и единственный счётчик (P3-02).

В bUnit с настоящим ClayGrid и изолированным источником из 24 тестов до правок прошли 7 и упали 17, после прошли 16 и упали 8. Девять переходов Failed → Passed подтверждены check.py proof по профильному прогону. Отдельный набор без методов P1-01 и Users прошёл 58/58, Node.js 54/54. Браузер и рабочая БД не использовались. Приложения не перезапускались и не публиковались.

Открыто P1-01. Восемь падений SmallPages и SizeBoundary сохранены без Skip. После отдельного централизованного исправления ClayGrid повторить весь набор StoreSearchFormTests и проверить отсутствие двойного счётчика для малых многостраничных выдач. ClayGrid и ClayTree не изменялись. Миграция не возобновлялась, статусы прежние. P2-02 и P3-01 отложены.
## 22.12.2026 — повторное ревью опубликованных исправлений

Ветка `fix/stores-search-pagination-20261222`. Clayzor #143 `47395bf5b52132d8a05c21bf97b4d8e7010c43b9` закрепляет Stores #2 `26253bae136a6ebeaf611deb6c41dabbbf626842`, Controls.Tests #80 `770f6b451d2fc3fe6e693f571a85d97aeb72d0e1` и Controls `125038ceb5f2d70a16a6d9f64ea4d49284235856`. Все три PR остаются Draft. Удалён ключ по размеру страницы, сохраняется порядок колонок. Проверено завершение устаревшего чтения с данными и с ошибкой при игнорировании отмены. Результат опубликованной версии 19/27, отдельный профиль 61/61. Восемь падений P1-01 воспроизведены. SHA-256 исходного StoreSearchFormTests.cs — `125C30CBA0399411A330339D661952FE331B4CA419484DFF65A42B7C5DDFAFD7`.

## 22.12.2026 — G1, локальная проверка до публикации

Локальная ветка Controls `fix/g1-pagination-20261222` от закреплённой ревизии. В ClayGrid.Paging.cs, ClayGridOptions.cs и ClayGrid.razor панель доступна при нескольких страницах, в Dynamic или от десяти строк. Явное отключение приоритетно. В Stores/Search.razor вместо локального счётчика включён ShowTotalWhenPagerHidden. Промежуточный вариант со старым счётчиком показал два «Всего:» при 8/5 и 9/1. Итоговый вариант показывает один.

Release-сборки решения до и после через dotnet build Clayzor.sln -c Release с отдельными каталогами артефактов — по 210 предупреждений, 0 ошибок. В dotnet vstest с фильтрами из final/filter.txt архива ClayGrid-G1-evidence.zip дважды пройдено 325/325, включая 27/27 исходных Stores. Проверены Persons с восстановленным размером 5, Users с локальной выборкой, DataLoader, Dynamic, секции, эффективные строки группировки и соответствие заголовков ячейкам. check.py proof подтвердил восемь переходов P1-01 и ещё четыре перехода для Persons, DataLoader и двух дублей. 54/54 проверок Node выполнены через node:test, node отсутствует в PATH. Контракты семи приложений и отдельный контракт Stores совпали.

Проверки без браузера и рабочей БД. Геометрия, Full HD и узкое окно не измерялись. Устаревший SqlException по-прежнему может попасть в общий ClayErrorService. Приложения не запускались. Коммитов G1 и обновления gitlink нет, PR не менялись. Миграции и их статусы без изменений. Следующий шаг владельца — независимое ревью и решение о записи в GitHub.

## 22.12.2026 — публикация G1 в связанных Draft PR

В [Clayzor #143](https://github.com/Postnn/Clayzor/pull/143) поверх `47395bf5b52132d8a05c21bf97b4d8e7010c43b9` закреплены три коммита G1.

- [Controls #30](https://github.com/Postnn/Clayzor.Lib.Web.Controls/pull/30) — `22943d742933bf1a1db97f10000213dfd62457fd`.
- [Stores #2](https://github.com/Postnn/Kesco.App.Web.Stores/pull/2) — `7be6fa53cae44b92e15d85d1b77044d43f5060d1`.
- [Controls.Tests #80](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/pull/80) — `784b013903cc4b3d19a27692deea48a7d6c1ce43`.

P1-01 исправлено в связанной серии. До отправки подтверждены 27/27 исходных Stores, 325/325 профильных проверок и 12 переходов Failed → Passed. Контрольные суммы исходников и тестов сверены с ClayGrid-G1-evidence.zip (SHA-256 `44B66C3AA62EA897A5B06D256A630E8C7AD6A875E615C9DDC803C75F5E7D291A`). SHA коммита суперпроекта и результат проверки чистой копии фиксируются в описаниях PR. После интеграции требуется совместная проверка G1 и Persons/Search, в том числе независимых изменений PersonSearchFormTests.cs. Миграции остаются на паузе.
