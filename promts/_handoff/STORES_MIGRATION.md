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

## 24.12.2026 — сдача ночной реализации Stores S03–S06 в main

Режим «Сдать ночь». Исходная база Clayzor 34c25c884fb175d81a515a9455ed702a3b77983c. Проверяемый интервал ночных TRX 23.12 с 23:31:02 до 23:50:59 МСК. Полная длительность ночной работы не установлена. Повторная сверка начата 24.12 в 10:40:06 МСК. Все 16 исходников и тестов совпали с ночными SHA256 и Git blob ID до и после обычного switch Stores. Входной gitlink Stores 7be6fa53cae44b92e15d85d1b77044d43f5060d1 — предок базы main, деревья совпали. В остальных трёх изменяемых модулях исходный gitlink равен базе ветки. Controls, Persons и ветка kimi не менялись.

### Состав

- S03 (5 IMPLEMENTED). В Services/StoreSearchEntry.cs и новом Services/StoreConditions.cs разбор источника, CLID, семейства URL и ограничений. Общий предел 500 до устранения дублей. Был пропущен 501-й повтор в другом семействе. Ночные before/after и proof для StoreLimitsTests.CombinedLimit подтверждают исправление. StoreExcept=41 плюс StoreSrchExceptions=42 исключают оба ID.
- S04 (4 IMPLEMENTED). Services/StoreUserContext.cs и новый Entities/Stores/StorePreferences.cs. Загрузка через DS_user не пишет. В обычном каталоге сохраняются принятые изменения текста и размера. Разовое предзаполнение не сохраняется. Повтор PageClose и неизвестный исход записи не ведут к повтору INSERT. Смена CLID 1→2→1 защищена поколением. Расширенные настройки проверены в модели.
- S05 (5 IMPLEMENTED). Новые Entities/Stores/StoreLookup.cs и DBSelect/Stores/StoreSelectDataSource.cs. Общий фильтр краткого и расширенного подбора и проверки ID. Отмена при смене компании с проверкой 1→2→1, разделение виртуальных счетов и складов, сторон договора. Источники пока без редакторов S08.
- S06 (7 IMPLEMENTED). Новый Entities/Stores/StoreFilter.cs, перегрузка StoreDirectoryRow.ReadAsync и Components/Pages/Search.razor. Общая группа OR, остальные AND, 14 текстовых режимов и 5 режимов Valid. Счётчик и серверная страница из одной выборки DS_person с дополнительным ключом. В общем SQLQueries.cs только SELECT_StorePreferences, StoreLookupSql, StorePageSql и SELECT_StoreDirectoryPage. Существующий INSERT_PersonPreference используется без изменения.
- Controls.Tests. Изменены StoreG1PaginationTests.cs и StoreSearchFormTests.cs. Добавлены StoreConditionsTests.cs, StoreLimitsTests.cs, StoreLookupTests.cs и StorePreferencesTests.cs. Девять новых файлов во всех модулях вместе. Состав и 21 отдельный результат находятся в files.csv и MATRIX.csv.

### Проверки и ограничения

Ночью Release 222 предупреждения, ошибок 0. Исходные 30 входа и 27 поиска прошли. Итоговые профиль 91/91, G1 278/278, общий без Browser 3659/3659, Node 54/54. Промежуточные сбои двух G1 при исчерпании ответов DS_user устранены расширением фикстуры. Тайм-аут UsersSearchTests.OrganisationsRestoreBothBranchesAndSaveSelectedDepartment при широком фильтре не повторился отдельно и в итоговом общем наборе. Причина нестабильности открыта.

Сегодня повторены dotnet build Clayzor.sln -c Release --no-restore -m:2 (178 предупреждений, 0 ошибок) и dotnet test tests/Clayzor.Lib.Web.Controls.Tests -c Release --no-build с фильтрами FullyQualifiedName:
- `~Tests.Store&!~Browser|~ClayGridG1ConsumerTests` — 91/91, включая 89 Stores.
- `(~ClayGrid|~StoreG1PaginationTests|~StoreSearchFormTests|~PersonSearchFormTests)&!~Browser` — 278/278. Размер 5 при 8 строках, один счётчик, порядок колонок, исчезновение страницы, задержанный ответ и следующая команда.
- `!~Browser` — 3659/3659, имена совпали с ночным suite.trx. Во всех трёх сегодняшних прогонах код 0, падений и пропусков 0.
- ClayzorUiCheck.py scan 25 файлов, ошибок 0. UI24/25/26 проверены через bUnit. TextRoundTrip меняет A→B→A во время чтения, старые данные и ошибка не возвращают таблицу, следующий поиск C получает 4 строки. Поздняя SqlException может отразиться в общем ClayErrorService. contract 25/25, budget расчётный, run --profile stores Node 54/54. Повтор SQLite на полученных командах Dapper дал 38 сценариев поиска и 24 команды справочников плюс 8 вариантов. verify.py успешен. Общий audit для пакета Stores не применим без Interfaces.csv (ночной код 2).

D1 остаётся открытым. StoreManager=7 с StoreSrchExceptions=42 отклоняется. Режим 12 отрицает все слова в поле, 16 отрицает любое, затем OR между полями. Пустая дата 0–3 не ограничивает. D2 требует проверки границы типа 20, виртуальных ID, банка и договоров 11/12. На форме доступны общий текст, поиск, размер и навигация. Прочие условия задаются через URL или модель. DeferredKeys блокирует ключи карточки, старую тройку ValidPeriod/From/To, StoreSrchQuery, параметры отчёта, id, personId и selected. Режимы с получателем закрыты до S09. Ввод без применения не сохраняется.

Реальные сотрудник, роли, DS_user/DS_person/DS_doc, непустая выдача SQL Server, геометрия, фокус, старый клиент и доставка BLOCKED. Рабочих записей, запуска приложений, IIS и браузера не было. Статус IMPLEMENTED на фикстуре. Следующее действие — независимое ревью опубликованных изменений, начиная с D1, S04 и полномочий S05. Очередь S07 и далее не начиналась.

Ночь — C:\ClayzorPackages\Night-20261223\Codex\result-20261223-232903. Сдача — C:\ClayzorPackages\Promts\Clayzor_Continue_20261224\Codex\result-20261224-104006.

Четыре модуля подтверждены в 10:43:43 МСК, через 3 мин 37 с от начала контрольного интервала. Автор коммитов Codex, задан только на время команд. Полные команды проверки находятся в commands.txt каталога сдачи.

### Подтверждённые версии модулей main

- [Clayzor.Lib.Entities](https://github.com/Postnn/Clayzor.Lib.Entities/compare/6450b2469e3cab007810025a5d2fd8e8e13afcdc...dc004dd36b1e390bcdc66244bfeb2ab0d7a7a3e8) — 6450b2469e3cab007810025a5d2fd8e8e13afcdc → dc004dd36b1e390bcdc66244bfeb2ab0d7a7a3e8
- [Clayzor.Lib.Web.DBSelect](https://github.com/Postnn/Clayzor.Lib.Web.DBSelect/compare/c4c62aa6b96bccb2b98e1c0351bd0f998b1eb25a...cf6e3eb025721fc391d406650b4cd106420b6cbb) — c4c62aa6b96bccb2b98e1c0351bd0f998b1eb25a → cf6e3eb025721fc391d406650b4cd106420b6cbb
- [Kesco.App.Web.Stores](https://github.com/Postnn/Kesco.App.Web.Stores/compare/537aa7f64bd11de2f8926db17bb8322d49da9b1f...7d08f1dcadacb071426896612bec6fc55798830e) — 537aa7f64bd11de2f8926db17bb8322d49da9b1f → 7d08f1dcadacb071426896612bec6fc55798830e
- [Clayzor.Lib.Web.Controls.Tests](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/compare/27d81a3bd1f2bb81bf8026362277177ea3576d50...fb4896981022f60eb5cc2c67b53b3639f50ab037) — 27d81a3bd1f2bb81bf8026362277177ea3576d50 → fb4896981022f60eb5cc2c67b53b3639f50ab037

## 24.12.2026 — Stores, повторная проверка [#145](https://github.com/Postnn/Clayzor/issues/145)

Goal исправлений, main e9f72d3e2f1fe1ecb5aa47fa5b2f613bde4a00fe. Контрольный интервал 11:05:36–11:16:38 МСК до подтверждения четырёх модулей. Ночные результаты выше сохранены. Сроки и статусы ниже относятся к этому запуску. Самопроверка автора. Не переходить к S07 и не закрывать Issue до независимого ревью.

### Исправления и открытые решения

1. StoreConditions и Search.razor. Активность Text отделена от значения и режима. Отключённый Query остаётся в профиле. Прямой и активный Query останавливают выдачу. V4 Search.aspx.cs 1435–1451 включает Text и Query в список галочек. Пустой современный ключ уступает настройке, затем подсказке (StoresPageHelper.cs 436–456). Старый Search= подавляет подсказку. Прямой Manager=7 без прямого режима не наследует исключение 2 или наличие 3. Противоречие значения и явного режима наличия даёт отказ. D1 по смешанным семействам остаётся открытым.
2. StorePreferences, StoreUserContext и Search.razor. Перед каждым INSERT Employee.GetCurrentAsync повторно сверяет Windows/SQL principal на том же соединении DS_user. Прямой вызов без подтверждения запрещён. Recheck проверяет исчезновение и смену сотрудника до первого или второго ключа. UnknownOutcome не повторяет INSERT. PendingWrite145 удерживает запись A, затем выполняет Б, ошибку либо смену CLID. После освобождения проверены владелец, число попыток и поиск C. ReopenAfterDelete моделирует удаление пустого параметра, новый экземпляр формы, CLID 11→12→11 и второго сотрудника. При очистке сначала снимается Text, сохраняются остальные галочки. Если удаление последней галочки вернуло бы общий отбор, форма предупреждает об очистке только в данном окне без изменения постоянного профиля. Нужен контракт владельца для постоянного пустого переопределения в этом случае. Служебных литералов нет.
3. StoreSearchEntry и StoreConditions.Valid. Для активного режима 0–3 без даты выбран текущий календарный день при открытии, чтобы избежать расширения. Явная пустая дата не ограничивает. Это защитное решение, точное совпадение V4 не заявлено. В Search.aspx.cs 1532–1545 проверяется null, но V4Control._value изначально пуст, DatePicker.Value при неудаче разбора присваивает пустую строку. Условие подстановки сегодня в V4 по этому пути не срабатывает. Зафиксировать решение при ревью. Тестовая дата 21.12.2026.
4. StorePreferenceSession.Sort и StorePageSql восстанавливают 12 ключей SearchResult.xslt через закрытую карту, до четырёх по приоритету и ID. Связанные подписи получены скалярно без потери строк. Повреждённая сортировка не заявляется как применённая и не перезаписывается. Проверены 24 страницы, разные порядки, дубли и NULL.
5. StoreScope, StoreLookup, StoreSelectDataSource и изолированный потребитель StoreDepartmentSelect.razor. DBSelect включает 20 в обоих справочниках, старый поиск требует >20. Обе перегрузки каталога сохраняют ночной контроль виртуального ID <0 и ресурса, более раннее поведение до ночи допускало любой тип −1. D2 по этому ограничению открыт. Учитываются массивы типов и распорядителей и отдельное явное AddVirtual для отсутствующего распорядителя. Только явный NoDependency разрешает отсутствие отбора по корням, компаниям или сторонам в поиске. Пустой обязательный набор отклоняется. DS_doc проверен отдельным подменным транспортом, без него отказ. Реального подключения и экрана S08 нет. Банк по БИК/SWIFT требует подтверждения эквивалентности старому клиенту. Лимит SearchAsync 1–500 с контрольной строкой. ExpandPageAsync сообщает HasMore, старый ExpandAsync отказывает при неполном наборе. В bUnit с настоящим ClaySelect смена A→Б→A пересоздаёт только зависимый контрол, снимает подпись, выбор и отвергает старое событие. После ошибки либо данных прежнего поколения принимается новый ID 11.
6. Entities/Stores/StoreCodes.cs. Ресурсы.КодРесурса 1 Деньги и 2 Товары по V4 Enums/Resources.cs и FOptTypeStoreIsAccount/IsWarehouse передаются через @VirtualResource из StoreLookup.VirtualResource и StoreDirectoryRow.ReadAsync. ТипыДокументов.КодТипаДокумента 2304/2308/2310/2311 по Enums/Docs.cs вынесены из частного enum в Entities. В SQLQueries.cs изменены только SELECT_StorePreferences, StoreLookupSql, StoreSortFields, StorePageSql, SELECT_StoreDirectoryPage.

### Проверки 24.12

Артефакты C:\ClayzorPackages\Promts\Clayzor_Continue_20261224\Codex\result-145-20261224. Реестр files.csv, MATRIX.csv, commands.txt, TRX, proof.txt и вывод моделей. До правки 11/11 упали. После правки check.py proof подтвердил все 11 переходов с прежними ожиданиями. StoreIssue145Tests.cs SHA256 7965AA0115F497948D57BF4FEC974E516D1441A80435BB25760E037BB98A47ED. Метод ProfileOff145 сохранил проверку команды. В промежуточном owners.trx 113/114, один поиск элемента до отрисовки. Исправлено ожидание строки через WaitForElement. Старые тесты сохранены, фикстуры дополнены чтениями Employee, проверками двух флагов и параметра ресурса.

- dotnet build Clayzor.sln -c Release --no-restore -m:2 — 224 предупреждения, ошибок 0.
- dotnet test tests/Clayzor.Lib.Web.Controls.Tests -c Release --no-build --filter с прежними фильтрами сдачи. after.trx 118/118, g1.trx 285/285, common.trx без Browser 3686/3686. Все 3659 прежних имён сохранены. В финальных наборах падений и пропусков 0. Наборы пересекаются.
- ClayzorUiCheck.py scan 29 файлов, 0 ошибок. UI24/25/26 покрыты G1, VanishedPage, TextRoundTrip и PendingWrite145. contract 25/25, budget расчётный, run --profile stores Node 54/54. Рабочие данные, браузер, службы и другие приложения не изменялись. Геометрия, фокус, SQL Server, триггер и фактические права BLOCKED.
- Из каталога тестов выполнить python -I Stores145/replay.py <after.trx> и python -I Stores145/lookups.py <after.trx>. Используются только доверенные TRX текущего профиля. На SQLite в памяти проверены 71 команда поиска, 34 команды справочников и 8 вариантов ресурса после адаптации диалекта. Старый фиксированный ID 8 не отличал инверсию режимов от корректного результата. Отдельная модель проверяет множества, порядок и COUNT. Интеграция SQL Server не подтверждена.

### Матрица S03–S06 на фикстуре

- S03-01 IMPLEMENTED — Origins, EmptyModern и RequiredManager. Прямой 7 перекрывает старые режимы 2/3. direct2 и direct3 дают 1,2. Пустой современный ключ получает 8 перед подсказкой 9.
- S03-02 IMPLEMENTED — SeparateRoutes, group и oldgroup. Тип 20 не попадает в старый Search. Обе перегрузки требуют знак ID и соответствующий ресурс.
- S03-03 IMPLEMENTED — MixedSearchCommand и excluded. Нет 41 и 42, конфликт с Manager закрыт отказом. CombinedLimit сохранён.
- S03-04 IMPLEMENTED — BadCard. Неверный и повторный ID не открывают создание.
- S03-05 IMPLEMENTED — DossierReturn и SearchScope. Сам формат не включает выбор.
- S04-01 IMPLEMENTED — ReopenAfterDelete и Recheck. CLID 11→12→11, другой сотрудник, общий default, отказ при потере личности и частичный успех.
- S04-02 IMPLEMENTED — Isolation, PersonalChanges, PendingWrite145. Выбор без DML, очередь обычного окна проверена при ошибке, повторе и смене CLID.
- S04-03 IMPLEMENTED — Modes и unknown. Сохранены 1–4, 11–24, 10010/10021 и неизвестный код. TextOff и DormantQuery не меняют набор при выключении.
- S04-04 IMPLEMENTED — RelatedSort, RejectedOrder145, UnknownOutcome. sort0–11 по две страницы, совпадающий COUNT=4, дубли, NULL. 5-й ключ отброшен.
- S05-01 IMPLEMENTED — TypeTwenty. scope.11 даёт -1,20,21, группа складов и счетов проверена для корней 1/2.
- S05-02 IMPLEMENTED — Store и Scope145. people.2–6 проверяют два распорядителя и два типа, код 10 отклонён, AddVirtual добавляет 13, выбранный 7 исключается в store. Limit и FiveHundred проверяют 499–501.
- S05-03 IMPLEMENTED — Department и CompanyRoundTrip. При A→Б→A сняты старые ID и подпись, поздняя ошибка и данные не мешают выбору 11 в новом поколении.
- S05-04 IMPLEMENTED — Filters. scope.0–3 дают 4, пусто, 4 и 8, 8. Банк и обычный хранитель проверены по разным критериям.
- S05-05 IMPLEMENTED — Scope145. docs.0–2 дают 1–4, 1–4 и 3,4 на отдельном транспорте. Нет DS_doc — отказ.
- S06-01 IMPLEMENTED — Commands nine и ten. 000000123 даёт 123, 0000000123 не добавляет поиск кода.
- S06-02 IMPLEMENTED — name и both дают 1,2 и 1. Раздельные предикаты Name и IBAN.
- S06-03 IMPLEMENTED — text11–24, split и neg12/16. 12 даёт 3,4,5,8, режим 16 даёт 5,8. NULL проверен отдельно.
- S06-04 IMPLEMENTED — missingDate при D=21.12.2026 даёт 1,2,7,8. explicitEmpty и disabledDate дают все 8 строк.
- S06-05 IMPLEMENTED — date1 даёт 3,4,5,6. Истёкшие карточки сторон разделены.
- S06-06 IMPLEMENTED — date2–4 дают 2,4,8 и 2,3,7 и 1,6. open совпадает с date4.
- S06-07 IMPLEMENTED — missing даёт -2,-1,4,5,41,42,123. Обе страницы каждого ключа сохраняют строки без связей.

### Подтверждённые версии main

- [Clayzor.Lib.Entities](https://github.com/Postnn/Clayzor.Lib.Entities/compare/dc004dd36b1e390bcdc66244bfeb2ab0d7a7a3e8...a5387bf02fc80b04f927ff70a55f514a637322c2) — dc004dd36b1e390bcdc66244bfeb2ab0d7a7a3e8 → a5387bf02fc80b04f927ff70a55f514a637322c2
- [Clayzor.Lib.Web.DBSelect](https://github.com/Postnn/Clayzor.Lib.Web.DBSelect/compare/cf6e3eb025721fc391d406650b4cd106420b6cbb...231a8379187c6e1393675e3d1ff5f59f4d022a33) — cf6e3eb025721fc391d406650b4cd106420b6cbb → 231a8379187c6e1393675e3d1ff5f59f4d022a33
- [Kesco.App.Web.Stores](https://github.com/Postnn/Kesco.App.Web.Stores/compare/7d08f1dcadacb071426896612bec6fc55798830e...dc1d97090ceb56ce1b11b59e7d50b17dca7d52ee) — 7d08f1dcadacb071426896612bec6fc55798830e → dc1d97090ceb56ce1b11b59e7d50b17dca7d52ee
- [Clayzor.Lib.Web.Controls.Tests](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/compare/fb4896981022f60eb5cc2c67b53b3639f50ab037...27967f3ffa43504f9b03407bd2fe884d61b2400e) — fb4896981022f60eb5cc2c67b53b3639f50ab037 → 27967f3ffa43504f9b03407bd2fe884d61b2400e

## 24.12.2026 — [#146](https://github.com/Postnn/Clayzor/issues/146), независимые данные для повторного ревью [#145](https://github.com/Postnn/Clayzor/issues/145)

База Clayzor [8fa8667](https://github.com/Postnn/Clayzor/commit/8fa8667d0c45c4257190ed56bc43a0ce0b304029). Состав #145 доступен по этому SHA. Ветка main. Изменены только четыре новых файла Stores146, gitlink тестов и эта запись. Продукт, прежние тесты, настройки Git, Persons, Controls, DALC и kimi не менялись. S07 не начат. Обе задачи оставить открытыми. Это доказательства автора для независимого ревью.

### Как повторить

Тесты [27967f3 → c0477334075ad2eb7b4347d17b5dfa3a50b0b69b](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/compare/27967f3ffa43504f9b03407bd2fe884d61b2400e...c0477334075ad2eb7b4347d17b5dfa3a50b0b69b). База 27967f3ffa43504f9b03407bd2fe884d61b2400e, новая версия c0477334075ad2eb7b4347d17b5dfa3a50b0b69b. Из корня подготовленного суперпроекта:

```powershell
$t='tests/Clayzor.Lib.Web.Controls.Tests'
$out=Join-Path $env:TEMP ('stores146-'+[guid]::NewGuid())
dotnet build Clayzor.sln -c Release --no-restore -m:2
dotnet test $t -c Release --no-build --filter 'FullyQualifiedName~Tests.Store&FullyQualifiedName!~Browser|FullyQualifiedName~ClayGridG1ConsumerTests' --logger 'trx;LogFileName=focus.trx' --results-directory $out
python -X utf8 -I $t/Stores146/verify146.py $out/focus.trx
dotnet test $t -c Release --no-build --filter '(FullyQualifiedName~ClayGrid|FullyQualifiedName~StoreG1PaginationTests|FullyQualifiedName~StoreSearchFormTests|FullyQualifiedName~PersonSearchFormTests)&FullyQualifiedName!~Browser'
dotnet test $t -c Release --no-build --filter 'FullyQualifiedName!~Browser'
```

[Новый стенд bUnit](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/blob/c0477334075ad2eb7b4347d17b5dfa3a50b0b69b/Stores146/Store146Screen.cs) использует Search, ClayGrid, StoreUserContext и два ScriptedConnection. [Модель](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/blob/c0477334075ad2eb7b4347d17b5dfa3a50b0b69b/Stores146/verify146.py) читает только доверенный TRX профиля. Реальные команды после Dapper получены через кнопки формы и страницы либо явно указанные API. Макет строк обеспечивает навигацию в bUnit. Проверка ID идёт отдельно по этим командам на новых синтетических строках, без данных и ожиданий replay #145. Модель SQLite в памяти снимает dbo, заменяет TOP на LIMIT, DATEADD на date, параметры дат на календарные ISO-строки и DBNull на NULL. Функция активных лиц заменена пустой таблицей только для подборов без даты. SQL Server, поведение триггера, рабочие права, collation, Web Forms, реальный клиент, браузер и геометрия BLOCKED. Никаких внешних отправок данных приложения.

### S03/S04 · дата и D1

[Valid и LegacyDatePath](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/blob/c0477334075ad2eb7b4347d17b5dfa3a50b0b69b/Stores146/Store146QueryTests.cs#L45). Для StoreSrchValidMode=0…4 без профиля зафиксирован день открытия D=29.02.2028. Входы StoreSrchValid отдельно отсутствует, пуст, 20280230, 20280228, 20280229, 20280301, 29.02.2028. Независимые ожидания совпали с выполнением команд в модели. «Все» означает 101,103,107,109,113,127,131,137.

| Режим | Нет ключа или задан D | Пусто | Ошибка | D−1 | D+1 |
|---|---|---|---|---|---|
| 0 | 101,107,131,137 | Все | Отказ | 101,103,113,127,131,137 | 101,109,131,137 |
| 1 | 103,109,113,127 | Все | Отказ | 107,109 | 103,107,113,127 |
| 2 | 107,109 | Все | Отказ | 103,107,109 | 109 |
| 3 | 103,107 | Все | Отказ | 103 | 103,107,113,131 |
| 4 | 101,137 | 101,137 | 101,137 | 101,137 | 101,137 |

V4 [старый StoreActual](https://github.com/KescoDev/Kesco.App.Web.V4.Stores/blob/ef702c191c66222b38a50a771f2cf22e13d8cb63/Stores/Search.aspx.cs#L209-L232) явно принимает yyyyMMdd, 1 и 0. На ошибке V4 снимает дату, Clayzor отклоняет. [Современная ветка](https://github.com/KescoDev/Kesco.App.Web.V4.Stores/blob/ef702c191c66222b38a50a771f2cf22e13d8cb63/Stores/Search.aspx.cs#L1489-L1545) вызывает [helper](https://github.com/KescoDev/Kesco.App.Web.V4.Stores/blob/ef702c191c66222b38a50a771f2cf22e13d8cb63/Stores/StoresPageHelper.cs#L436-L456) и [DatePicker.Value](https://github.com/KescoDev/Kesco.Lib.Web.Controls.V4/blob/0ac108d786aa8415464239e1027fbce8bfc15971/DatePicker.cs#L76-L102). Исходное [значение пустое](https://github.com/KescoDev/Kesco.Lib.Web.Controls.V4/blob/0ac108d786aa8415464239e1027fbce8bfc15971/Control.cs#L166). В модели ru-RU TryParse принимает 29.02.2028, отвергает 20280229 и невозможный день. Для null строка становится пустой, проверка null на странице не подставляет сегодня. В [предикате V4](https://github.com/KescoDev/Kesco.App.Web.V4.Stores/blob/ef702c191c66222b38a50a771f2cf22e13d8cb63/Stores/Search.aspx.cs#L1000-L1086) режимы 0–3 без ValueDate дают все ID. В Clayzor отсутствие ключа делает выборку как D. Риск виден по 103 и 109 в режиме 0. Требуется выбрать совместимость или защитную подстановку. Минимальное место решения — StoreConditions.Valid и описание применённой даты.

[Priorities](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/blob/c0477334075ad2eb7b4347d17b5dfa3a50b0b69b/Stores146/Store146QueryTests.cs#L125). Вход Search=pear&StoreSrchText=plum&_StoreSrchText=fig при профиле lime и Checked=Text. [TryOldParameters](https://github.com/KescoDev/Kesco.App.Web.V4.Stores/blob/ef702c191c66222b38a50a771f2cf22e13d8cb63/Stores/Search.aspx.cs#L70-L157) выбирает старую ветку и пропускает современную. Если приоритет старый, ID 211, если прямой современный, 223. В Clayzor наблюдается отказ без команды. Раздельно пустой современный ключ с сохранённым значением даёт 227, подсказка без настройки 229, пустой старый ключ подавляет подсказку и даёт все четыре. D1 открыт. До выбора приоритета сохранить отказ, чтобы не потерять ограничение.

### S04 · сохранение и смена владельца

[ClearAndReopen](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/blob/c0477334075ad2eb7b4347d17b5dfa3a50b0b69b/Stores146/Store146ProfileTests.cs#L78). Модель DS_user удаляет пустой ключ, затем читает личное, общее и default. При Checked=Manager,Text сотрудник 54 очищает LOCAL в CLID 11. Попытки Checked=Manager → Text='' сохраняют Manager. Новые формы 11→12→11 дают пусто → COMMON → пусто. У 87/11 — DEFAULT. При последней Text и наследуемой Text ожидали предупреждение, ноль записей и LOCAL → COMMON → LOCAL, это и получено. Разовый return=1 не вызывает поиск, отдельная сессия выбора читает только Fields и не пишет. Нужен выбор владельца лишь для постоянного подавления наследуемой последней галочки. Текущий протокол удаления не кодирует различие между пустым значением и наследованием. Не вводить магический литерал.

[SecondKey](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/blob/c0477334075ad2eb7b4347d17b5dfa3a50b0b69b/Stores146/Store146ProfileTests.cs#L122) и [DuplicateClose](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/blob/c0477334075ad2eb7b4347d17b5dfa3a50b0b69b/Stores146/Store146ProfileTests.cs#L176). Точки наблюдения — реальный вызов команды, таблица модели и новая форма.
- После 54/11 Text=FIRST задержан второй INSERT Checked=Manager,Text. Переход на 12 до освобождения скрывает команду поиска. Затем 54/12 Text=NEXT, никакой перезаписи 11. При успехе и при потере подтверждения после применения новый 11 показывает FIRST, при отказе второго ключа — пусто. Один и тот же отказ клиента допускает два разных состояния данных. При смене сотрудника перед вторым INSERT зарегистрирована только первая попытка, 87 открывает 12 с DEFAULT.
- Для PageClose задержана вторая попытка после Text=ONE, Results=13. Повтор до ответа и после него не добавил DML. Пока запись не завершена, смена владельца в самой сессии отклоняется. Новый поиск в новой форме даёт размер 13 при успехе и потере подтверждения после применения, 50 при отказе. Не повторять неопределённую запись. Если требуется атомарность двух ключей, сначала определить контракт сохранения пары. Модель не доказывает транзакционность DS_user.

### S05 · границы и потребители

[GroupsAndLimit](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/blob/c0477334075ad2eb7b4347d17b5dfa3a50b0b69b/Stores146/Store146QueryTests.cs#L162). Проверены быстрый и расширенный списки и проверка по коду. Общий набор включает 19, 20, 21, 1, виртуальный тип −1 с ID −811/−812 на ресурсах 1/2 и положительный 822. Ожидания по контексту и факт:
- [V4 Search](https://github.com/KescoDev/Kesco.App.Web.V4.Stores/blob/ef702c191c66222b38a50a771f2cf22e13d8cb63/Stores/Search.aspx.cs#L160-L185) при −2 берёт типы >20 и −1. [Прежний публичный путь](https://github.com/Postnn/Clayzor.Lib.Entities/blob/6450b2469e3cab007810025a5d2fd8e8e13afcdc/SQLQueries.cs#L12-L29) давал −812,−811,821,822. Обе нынешние перегрузки дают −812,821. При −1 результат −811,801. D2 требует решения о допустимости ужесточения публичного контракта для существующих клиентов. Если нужна обратная совместимость, разделить политику перегрузок в Entities, не ослаблять общий контроль без решения.
- [DBSelect складов](https://github.com/KescoDev/Kesco.Lib.Web.DBSelect.V4/blob/78dac69f24ce2595c528c6991729a8448b4bc49a/DSO/FOpt/Store/FOptTypeStoreIsWarehouse.cs#L28) и [типов](https://github.com/KescoDev/Kesco.Lib.Web.DBSelect.V4/blob/78dac69f24ce2595c528c6991729a8448b4bc49a/DSO/FOpt/StoreType/FOptTypeStoreIsWarehouse.cs#L28) используют ≥20. При −2 получены склады −812,820,821 и типы −1,20,21. При +2 только 820,821 и 20,21. Выбранный 820 убирается и не разрешается повторно. При пустой обязательной зависимости три операции для каждого из ресурсов, подразделений и договоров отказали до SQL.
- Только БИК 71, только SWIFT 72, оба 74 вошли в банк, без обоих 73 только в обычный список. Это поведение текущего PersonSimpleLookupData. Равенство [V4 PersonWhereSearch=3 и PersonType=4](https://github.com/KescoDev/Kesco.App.Web.V4.Stores/blob/ef702c191c66222b38a50a771f2cf22e13d8cb63/Stores/Store.aspx.cs#L646-L654) без реального источника не доказано. В src текущий каталог вызван Stores/Search, источник используется компонентом StoreDepartmentSelect. Прямых вызовов старой перегрузки другими приложениями в данном дереве не найдено. Риск внешнего потребителя открыт.
- 503 ID подряд от 6001. У подбора 6500 последний видимый, 6501 контрольный для HasMore, оба отдельно разрешаются, 6504 отсутствует. У подбора нет API второй страницы. Если нужна прокрутка за лимит без уточнения, определить контракт отдельно. В каталоге реальный переход на следующую страницу передаёт диапазон 501–1000, возвращаются 6501–6503, COUNT=503.

### S06 · отрицания, версии и страницы

[PredicatesAndPages](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/blob/c0477334075ad2eb7b4347d17b5dfa3a50b0b69b/Stores146/Store146QueryTests.cs#L147). Для «red blue» режимы описания и филиала 12/12 дали 301,302,303,304. 12/16 дали 302,304. 16/12 дали 303,304. 16/16 дал 304. В общем OR запись 301 с разнесёнными словами входит только в 12, 307 с одними NULL отсутствует. Умышленная инверсия одной ветки 12/16 только в памяти даёт 301,303 вместо 302,304. Проверка различает эти исходы.

На D истекла только карточка хранителя у 113 и только распорядителя у 127. Обе строки попали в режим 1. У 131 две версии одинаковой подписи, перекрывающиеся записи второй стороны не размножили результат EXISTS. Шесть связанных сортировок с одинаковыми подписями, отсутствующим ключом и ненайденной ссылкой проверены по независимому порядку NULL → A → M, затем IBAN DESC и ID. Для каждой получено 3+3+2 уникальных ID, COUNT=8 на каждой странице. Пример по хранителю — 421,431,419 → 433,401,439 → 409,443. Уникальность ключей самих справочников в SQL Server требует отдельной проверки.

### Итог сдачи

Release 178 предупреждений, 0 ошибок. Профиль 132/132, G1 285/285, общий без Browser 3700/3700, 0 пропущенных, 0 упавших. Сохранены все 3686 прежних имён, добавлено 14 тестов. Все 154 команды проверены моделью. UI 1.2 scan 17 файлов, 0 ошибок. Сигналы UI24/25/26 покрыты G1, VanishedPage и сценариями ожидания. contract 25/25, budget расчётный, Node 54/54. Команды, SHA и необъединённые прогоны — C:\ClayzorPackages\Promts\Clayzor_Continue_20261224\Codex\result-146-20261224-115235. Начало сверки 11:52:35 МСК, подтверждение main тестов 12:00:47. Далее независимое ревью #145 и #146. Никаких изменений рабочего кода или решений владельца эта сдача не вносит.

## 24.12.2026 — [#150](https://github.com/Postnn/Clayzor/issues/150), исправления до R2

База main 290aa3ee1a1af1e0cdc14e7036ccd8052044552a, начало проверки 12:35:44 МСК. Цель ограничена S04–S06. Восемь файлов. В SQLQueries.cs изменений нет. DBSelect, Persons, Employee, DALC, Controls и форматы не менялись. Вопросы D1/D2, последней галочки и старых API из #145 открыты.

### Поведение на форме

- StoreUserContext.Invalidate, RequireAsync и Search.razor. Открытие CLID ждёт запись до получения сотрудника. Отказ второй проверки инвалидирует снимок и поколение, снимает готовность и результаты, останавливает запрос. Повторный вход в той же сессии требует исходный ID через Employee. В Store150Tests.Owner у 54/11 и Manager=321 разрешена только первая запись FIRST. При удержании второй проверки меняется 54→87 либо 54→нет сотрудника, с переходом на 12 и без него. В этом же экземпляре нет загрузки 87/12, кнопки, таблицы или второй записи, поздний OnClick не вызывает SQL. После восстановления 54 и повторного открытия 12 команда получает ORIGINAL. До исправления оставался кэш 54. Реального инцидента в БД не установлено.
- LocalSize. Локальная очистка при наследовании не записывает Text и Checked, но принимает отдельный размер. После 50→5 ровно один Results=5. Повторный поиск сохраняет предупреждение. При открытии 11→12→11 видны LOCAL/5, COMMON/50, LOCAL/5. У второго сотрудника OTHER/50. Решение о постоянном подавлении наследования не принято.
- EmptyMode, AppliedDay, Store150RecoveryTests.Predicates и Store150Modes.py. Сравнение учитывает и режим, и активность. При пустом тексте режим 23 даёт ID 31 (пусто), 24 даёт 32 (X). Ввод X переводит в 11, удаление после явной правки отключает условие и возвращает 31,32,33 (включая NULL). Проверены подпись, галочка и повторный вход. StoreConditions.Valid сообщает фактически подставленный календарный день. Условия входных URL не переопределялись.
- Shrink и Pending. По [V4 Update](https://github.com/KescoDev/Kesco.App.Web.V4.Stores/blob/ef702c191c66222b38a50a771f2cf22e13d8cb63/Stores/TemplatedSqlResult.cs#L186-L197) при исчезновении страницы один запрос первой даёт COUNT, при необходимости один переход к вычисленной последней. 101→100 даёт 51–100, 151→57 даёт 51–57, 51→50 и →0 остаются на первой. Повторное исчезновение при следующем чтении прекращает цикл с предупреждением. Сохранены исключения, порядок и штатный счётчик. Проверены отмена и поздние данные либо ошибка, текущая ошибка и следующие команды после смены фильтра.

### Подбор лиц

Entities/Stores/StoreLookup.ReadAsync для непустого текста передаёт штатному sp_Лица_Поиск параметры PersonSearchQuery с WhereSearch/PersonType 3/4 либо 1/0. Существующий способ HowSearch=1. Запас Top равен числу разных выбранных ID сверх запрошенного лимита с контрольной строкой. Исключения применяются до Take. Пустая строка и разрешение ID остаются на PersonSimpleLookupData с проверкой допустимости. В Store150BankTests на модели 71 найден по БИК 044525777, 72 по SWIFT TESTXX77, 74 по названию, 73 доступен обычному подбору. После исключения 74 его нет в обоих списках и по ID. Проверены 500 и HasMore. Старый поиск смотрел только в НазваниеRL. Проверены команда, маски и получатель. Эквивалентность самой процедуры, верхний предел Top, полнота при возможных дублях и соответствие маски реальным данным OPEN до стенда. Проверка ExcludeBeforeTake моделирует сырой ответ процедуры, она сама по себе не доказывает ошибку старого SQL NOT IN.

### Проверка

Каталог C:\ClayzorPackages\Promts\Clayzor_Continue_20261224\Codex\result-150-20261224. Исходные два файла регрессий не менялись между прогонами. before.trx по FullyQualifiedName~Store150 на исходной сборке 2 прошли, 15 упали, 0 пропущены, код 1. check.py proof для каждого из 15 в focus.trx — код 0. Состав и SHA в files.csv и regression.csv. Точные команды и фильтры в commands.txt.
- dotnet build Clayzor.sln -c Release --no-restore -m:2 — код 0, 178 предупреждений, 0 ошибок. dotnet test tests/Clayzor.Lib.Web.Controls.Tests -c Release --no-build. Фильтры профиля и G1 из записи #146, коды 0, соответственно 155/155 и 285/285, без пропусков. Наборы пересекаются.
- FullyQualifiedName!~Browser — common.trx 3721/3723, код 1. PersonSearchR3Tests.CanceledReadKeepsTwoAcceptedSortColumns получил 1 вместо 31, NetFormTests.ExpiredReturnDateDoesNotBlockNormalSave не нашёл текст «просрочено». Изолированно 2/2, код 0. Повтор на том же составе repeat.trx 3723/3723, 0 пропусков, код 0. Причина нестабильности не установлена, исходное падение сохранено.
- ClayzorUiCheck.py scan 18 файлов, ошибок 0. UI24/25/26 проверены bUnit на настоящем гриде. contract 25/25, budget расчётный, run --profile stores Node 54/54. Все коды 0. Python -X utf8 -I с focus.trx — Stores145/replay.py 71, Stores145/lookups.py 34+8, Stores146/verify146.py 154, Store150Modes.py 6, коды 0. SQLite только изолированная модель. SQL Server, триггеры, фактические права, процедура, геометрия, браузер и фокус не проверены. Следом только дополнительное задание #146 R2 на опубликованной базе. Не начинать S07 или слияние.

### Сравнения опубликованных модулей main

- [Clayzor.Lib.Entities](https://github.com/Postnn/Clayzor.Lib.Entities/compare/a5387bf02fc80b04f927ff70a55f514a637322c2...2a32533ac3e50f10631f156c2dc984a886bbcefc) — a5387bf02fc80b04f927ff70a55f514a637322c2 → 2a32533ac3e50f10631f156c2dc984a886bbcefc
- [Kesco.App.Web.Stores](https://github.com/Postnn/Kesco.App.Web.Stores/compare/dc1d97090ceb56ce1b11b59e7d50b17dca7d52ee...91e02e1f6406965ad748578fdde8751c0f37c3db) — dc1d97090ceb56ce1b11b59e7d50b17dca7d52ee → 91e02e1f6406965ad748578fdde8751c0f37c3db
- [Clayzor.Lib.Web.Controls.Tests](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/compare/c0477334075ad2eb7b4347d17b5dfa3a50b0b69b...67edc3c0a27dee995d330fe53ae51287e7c9591c) — c0477334075ad2eb7b4347d17b5dfa3a50b0b69b → 67edc3c0a27dee995d330fe53ae51287e7c9591c

## 24.12.2026 — [#146 R2](https://github.com/Postnn/Clayzor/issues/146#issuecomment-8028239872), доказательства на версии #150

База main e4d85089b14ad84d66e5097bae9b989ee9dc212e. Проверка начата в 12:45:33 МСК после подтверждения #150. Новые файлы только в [Stores146R2](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/tree/66ef4c4dc6ee79312291e74c28da72092613540a/Stores146R2), плюс gitlink тестов и эта запись. Прежние тесты, модели и рабочий код не менялись.

### P1. Происхождение #145

Архив result-145-20261224 содержит files.csv, proof.txt, before.trx, after.trx. В [evidence.json](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/blob/66ef4c4dc6ee79312291e74c28da72092613540a/Stores146R2/evidence.json) опубликованы хеши TRX и исходников, имена тестов, 11 переходов и 75 обезличенных SQL-команд с параметрами. Приведены имена методов профиля без внешних аргументов и полный список случаев R2. Полный набор также имеет отпечаток отсортированных имён методов с учётом повторов.

- В файле StoreIssue145Tests.cs на диске 5312 байт UTF-8 без BOM. Строки 1–104 завершаются LF, только 105-я CRLF. SHA256 7965aa0115f497948d57bf4fec974e516d1441a80435bb25760e037bb98a47ed совпадает с files.csv и прежним handoff. Для воспроизведения взять Git-содержимое как байты, заменить только финальный LF на CRLF. Это не преобразование всего файла.
- После удаления единственного CR получены ровно 5311 байт с SHA256 e84e3a2d473a5ffa137347a32fa411aacf9c38787f717d16efcef204f8e0c336. Побайтное равенство с 27967f3, c047733 и базой R2, blob 11cf9e95219ab9e3a339752a9f2e31e0a18d8a7e. Все десять сценариев этого файла совпадают. Одиннадцатый ProfileOff145 находится в StoreSearchFormTests.cs. Архив не содержит отдельного снимка всей исходной фикстуры до правок. TRX доказывает статусы, сам по себе не доказывает тождество исходников.
- Повторены check.py proof для всех 11 пар на исходных TRX. Дополнительно собраны две отдельные копии по gitlink e9f72d3 и 8fa8667. В обеих взяты идентичные байты двух тестовых файлов из 27967f3, включая StoreSearchFormTests.cs blob 47b125a8e3ad252b92bc2a2ff0a5d2f83a9ea220. При подготовке первая сборка пропустила ClayAppSettings.cs из-за слишком широкого исключения конфигураций, восстановлен исходник соответствующего SHA. Фильтр FullyQualifiedName~StoreIssue145Tests|FullyQualifiedName~ProfileOff145. pre.trx 0/11, код 1 по ожидаемым причинам, post.trx 11/11, код 0. Повторный proof дал 11 из 11 с теми же ожиданиями. Оба комплекта сохранены без переписывания прежнего результата.

### P2. [Сортировка и настройки](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/blob/66ef4c4dc6ee79312291e74c28da72092613540a/Stores146R2/StoreR2Commands.cs)

1. Профиль восстанавливает Склад ASC, IBAN DESC, Филиал ASC, Примечание DESC. Пятый От DESC отброшен. Проверены действующая команда, 32 строки, все 16 комбинаций полей по два ID, 7 страниц, COUNT=32 и объединение без потерь. При отдельном физическом ключе правильное начало 31,32,29,30,27. Удаление ID даёт 32,31,30,29,28, третьего поля 27,28,31,32,25, четвёртого 29,30,31,32,25, обоих 25,26,27,28,29. Все четыре мутации обнаружены. При явном четвёртом ID DESC дополнительный ID ASC не появился. Строки bUnit задаются транспортом. Независимая модель выполняет SQL с другим порядком вставки.
2. У ID 1 ссылка 999 без подписи, у 2 NULL, у 3 Alpha. Действующий подзапрос даёт NULL в первых двух случаях, порядок 1,2,3. В [V4](https://github.com/KescoDev/Kesco.App.Web.V4.Stores/blob/ef702c191c66222b38a50a771f2cf22e13d8cb63/Stores/Search.aspx.cs#L958-L975) ожидается #999 вместо первого NULL, на данной модели 2,1,3. Требуется решение владельца об использовании #код в StoreSortFields. Порядок символов в реальной collation не проверен.
3. Реальный SELECT_StorePreferences передан в модель с локальной записью раньше общей при вставке. Для 11 получены COMMON,LOCAL именно в этом порядке, Inherited=COMMON. Для 12 только COMMON. Для 0 COMMON и Inherited=DEFAULT. Отдельно проверено принятие последней строки через Dapper. Вход return=1 отказал до чтения профиля.
4. Unknown. Вспомогательные Encode(Decode(10,true)) и Encode(Decode(0,false)) дали 21 и 1, 777 остался 777. При неизменённом профиле нет DML. При правке соседнего Results сохраняется только 5, исходные номера остаются нетронутыми. Неактивный режим не фильтрует, активный неизвестный даёт отказ до команды. Реальной перезаписи неизвестного кода на этом пути не обнаружено. При подключении редактора следует разделять сырой номер и распознанное значение, не применять обратное преобразование к нераспознанному коду.

### P2. [Результат подбора](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/blob/66ef4c4dc6ee79312291e74c28da72092613540a/Stores146R2/StoreR2LookupTests.cs)

- Непустой ScriptedConnection на всю последовательность SearchAsync, ExpandPageAsync, GetByIdAsync. После Dapper проверены объекты и подписи. Быстрый список 93,94,92 с HasMore, расширенный добавляет 95. Код 96 не разрешён, 97 выбран и не запрашивается. У 92 DisplayName и FullName Dock/RX, GetCaption RX/Dock. Пустые части и 21 знак подстановки проверены отдельно.
- 499/500/501/503 строк дают соответственно 499/500/500/500 объектов и HasMore false/false/true/true. 6501 доступен по ID при наличии. При 503 строках на том же транспорте каталог возвращает 6501–6503 с COUNT 503 на второй странице. У самого источника выбора второй страницы нет.
- Синтетический DS_doc. Прямой, дочерний и соседний тип одного родителя попадают в отбор, посторонний 400 исключён. Для 7 и 8 по любому 41–44, по всем 43, при 7 дважды 41,43,44, при 8 отдельно 42,43. Двойная связь 7 не заменяет 8. При пустой обязательной зависимости и отсутствии DS_doc отказ до SQL. Команд на канале лиц нет.

### Запуск и ограничения

Из корня после dotnet build Clayzor.sln -c Release --no-restore -m:2 выполнить dotnet test tests/Clayzor.Lib.Web.Controls.Tests -c Release --no-build с фильтрами из #146, TRX профиля передать [verify_r2.py](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/blob/66ef4c4dc6ee79312291e74c28da72092613540a/Stores146R2/verify_r2.py). Без SDK команды можно повторить по опубликованной фикстуре:

```powershell
$r='tests/Clayzor.Lib.Web.Controls.Tests/Stores146R2'
python -X utf8 -I "$r/verify_r2.py" "$r/evidence.json"
```

Даты преобразуются по типу параметра, строка ABCT00:19 остаётся целой. В SQLite только модель SELECT с адаптацией TOP, DATEADD, ISNULL и dbo. Не подменяет SQL Server, триггеры, права, collation, фактическое разрешение контрактов DS_doc или геометрию UI. Реальные интеграции BLOCKED.

Сборка 32 предупреждения, ошибок 0. В пробной версии новых тестов 12/18, исправлены инициализация DapperColumnMapper и выбор описания сортировки вместо первого details. Повтор 18/18. Первый общий профиль Stores 172/173, код 1. В SingleTotalAcrossPages журнал команд оказался пуст на первой проверке, причина нестабильности не установлена. Сохранены исходный TRX и изолированный повтор 1/1. Тот же профиль на неизменной сборке 173/173, G1 285/285, общий без Browser 3741/3741, код 0, без пропусков. Все 3723 прежних имени сохранены. Профили пересекаются. UI 1.2 scan 19 файлов, ошибок 0, UI24/25/26 проверены bUnit, contract 25/25, budget расчётный, Node 54/54. Повтор на stores.trx — обе модели #145 71 и 34+8, #146 154, #150 6, R2 75, коды 0. Вывод R2 по TRX и проверенной JSON-фикстуре идентичен. Каталог C:\ClayzorPackages\Promts\Clayzor_Continue_20261224\Codex\result-146-R2-20261224. Следующий шаг — независимое ревью #150 и R2. S07, интеграция веток и закрытие задач не выполнялись.

### Сравнение main тестов

- [Clayzor.Lib.Web.Controls.Tests](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/compare/67edc3c0a27dee995d330fe53ae51287e7c9591c...66ef4c4dc6ee79312291e74c28da72092613540a) — 67edc3c0a27dee995d330fe53ae51287e7c9591c → 66ef4c4dc6ee79312291e74c28da72092613540a

## 24.12.2026 — [#150 R2](https://github.com/Postnn/Clayzor/issues/150#issuecomment-8029162914)

База e5440f49716e1fd99921cab0769b3b6e3cc596ee, main. Начало 13:10:32 МСК. Цель исправлений, S07 и merge исключены. Артефакты C:\ClayzorPackages\Promts\Clayzor_Continue_20261224\Codex\result-150-R2-20261224. Исходные SHA256 и blob ID в files.csv, точные команды в commands.txt. Сохранены исходные и промежуточные TRX.

### Наблюдения

- [Store150RouteTests](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/blob/c9e473cc2def8a730388cb78230465ba87536f0e/Store150RouteTests.cs) использует Router, RouteView и рабочий Search без layout и без ручного Render после навигации. На прежней версии адрес 12 оставлял ELEVEN и изменение StoreExcept оставляло 41. Теперь Search.razor слушает LocationChanged, отписывается при Dispose и объединяет повторные события одного открытия. На одном экземпляре 54/11→12→11 получены ELEVEN/5, TWELVE/9, ELEVEN/5. Запись updated ушла один раз в 54/12. Следующая команда приняла 42 вместо 41. При return=1 нет нового профиля и старая кнопка не исполняет поиск. Позднее чтение и переход во время второй записи проверены с сохранением владельца и при смене 54→87.
- StoreUserContext.RequireAsync проверяет IsAuthenticated и Name до обращения за сотрудником, после ожидания и при повторном использовании. Сохраняет привязку к первому ID. Store150AuthenticationTests и IdentityLoss проверяют неподтверждённое имя, пустую identity, поздний ответ, отказ 87 и восстановление 54. Неаутентифицированный вход не запрашивает Employee. Клиенту не передаётся право выбирать сотрудника.
- В PendingSubmit до завершения второй проверки A пользователь вводит B и нажимает поиск. Было две команды и один отображаемый грид bUnit, стало одна команда и ни одного грида. При смене режима или размера новый поиск ждёт сохранения. При независимой правке чтение может идти параллельно, публикация строк ждёт предыдущего исхода. После подтверждения принят B и следующая C, после отказа нет выдачи или повторной записи. Наблюдение рендера в bUnit не доказывает инцидент в браузере или рабочей БД.
- В Entities изменён только StoreLookup.ReadAsync. Для доступного лица с пустой кличкой три ветки дают #71 (процедура, пустой поиск, ID), выбранный и отсутствующий ID не создаются. Пустая подпись склада сохраняет прежний контракт. Проверки Store150FaceTests, StoreR2LookupTests.Captions. Общие SQLQueries.cs, DBSelect, Employee, DALC, Controls и Persons не менялись.
- HowSearch остаётся OPEN. В [V4 DSOPerson](https://github.com/KescoDev/Kesco.Lib.Web.DBSelect.V4/blob/78dac69f24ce2595c528c6991729a8448b4bc49a/DSO/DSOPerson.cs#L49-L55) int по умолчанию 0. DBSPerson задаёт Top=9, Store.SetStoreType меняет области и тип. [SQLGetInnerParams](https://github.com/KescoDev/Kesco.Lib.Web.DBSelect.V4/blob/78dac69f24ce2595c528c6991729a8448b4bc49a/DBSelect.cs#L255-L292) передаёт свойство без пропуска нуля. [GetPropertyValue](https://github.com/KescoDev/Kesco.Lib.Web.Controls.V4/blob/0ac108d786aa8415464239e1027fbce8bfc15971/Select.cs#L1997-L2027) преобразует DateTime и Boolean, оставляет int, [DALC](https://github.com/KescoDev/Kesco.Lib.DALC/blob/47f7104f71f4e102e1d2080cc59b6daf5c0c82c8/DBManager.cs#L113-L161) передаёт его в AddWithValue. По статическому пути V4 ожидается 0. В текущей команде dbo.sp_Лица_Поиск 3/4 и 1/0, HowSearch=1, Top=1001 при 500 выбранных и лимите 500. Модель начала слова North даёт 71, вхождения также TrueNorth 72. Для банка 0445 в начале и середине БИК даёт 71 либо 71,72. Обычный хранитель по этому БИК не найден. Семантика процедуры и допустимый Top не доказаны. Не меняли 1 на 0/2 без подтверждения. Владельцу выбрать ожидаемый режим после сверки процедуры.

### Проверки

- baseline.trx 2 прошли и 17 упали, код 1. after.trx 19/19, код 0. check.py proof для 17 Failed → Passed по тем же случаям, коды 0, SHA256 всех трёх новых тестовых файлов одинаковы между прогонами. IdentityLoss на старой версии также зависел от пропущенной навигации, отдельный Denied воспроизводит непосредственно отсутствие проверки identity. В промежуточном focus.trx 190/192, исправлена пропущенная ветка пустого подбора банка и хранителя.
- dotnet build Clayzor.sln -c Release --no-restore -m:2 — 222 предупреждения, ошибок 0. dotnet test tests/Clayzor.Lib.Web.Controls.Tests -c Release --no-build. Широкий профиль из #146 дважды 191/192, код 1. В stores.trx у ClayGridG1ConsumerTests.LocalPagesAndSelection тайм-аут ожидания пустой очереди, в verified.trx SizeBoundary(999) ожидал 9, получил 11. Изолированно 1/1 и 9/9. Неустановленная нестабильность, оба исхода сохранены. Попытка proof по красному широкому набору отклонена, использован точный фильтр трёх классов (paired.txt). G1 285/285, общий FullyQualifiedName!~Browser 3760/3760, коды 0. Сохранены все 3741 прежних имени. В перечисленных прогонах пропусков 0. Наборы пересекаются.
- UI 1.2 scan 21 файл, ошибок 0, UI24/25/26 проверены bUnit. contract 25/25, budget расчётный, Node 54/54. Python -X utf8 -I на свежем verified.trx — Stores145/replay 71, lookups 34+8, Stores146/verify146 154, Store150Modes 6, Stores146R2/verify_r2 75, коды 0. Синтетика и модели не подтверждают SQL Server, триггеры, права, фактическое поведение процедуры или браузер. Следующая задача только #146 R3 на подтверждённых gitlink.

### Сравнения main

- [Clayzor.Lib.Entities](https://github.com/Postnn/Clayzor.Lib.Entities/compare/2a32533ac3e50f10631f156c2dc984a886bbcefc...f895169bd75567c022aabe1df89d74db9a394548) — 2a32533ac3e50f10631f156c2dc984a886bbcefc → f895169bd75567c022aabe1df89d74db9a394548
- [Kesco.App.Web.Stores](https://github.com/Postnn/Kesco.App.Web.Stores/compare/91e02e1f6406965ad748578fdde8751c0f37c3db...a5f0defe25c89702219097b22a27aa1b6a265a42) — 91e02e1f6406965ad748578fdde8751c0f37c3db → a5f0defe25c89702219097b22a27aa1b6a265a42
- [Clayzor.Lib.Web.Controls.Tests](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/compare/66ef4c4dc6ee79312291e74c28da72092613540a...c9e473cc2def8a730388cb78230465ba87536f0e) — 66ef4c4dc6ee79312291e74c28da72092613540a → c9e473cc2def8a730388cb78230465ba87536f0e

## 24.12.2026 — [#146 R3](https://github.com/Postnn/Clayzor/issues/146#issuecomment-8029184150), проверка после #150 R2

База main 2fa2703dbf9c4f5a9df165e00440c8896ad32721, начало 13:21:04 МСК. В тестах только новые Stores146R3 и синхронизация StoreG1PaginationTests. Исторический Stores146R2/evidence.json неизменён. Ни одного изменения продукта, общего контроля или чужих тестов.

### S05-02 · чувствительность проекции

[StoreR3ProjectionTests](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/blob/6ee9b3ec9442680fbd52345f007fbe477c5eb5bd/Stores146R3/StoreR3ProjectionTests.cs) фиксирует команды, параметры и объекты DBSelect после Dapper. ScriptedConnection возвращает заданные строки. [verify_projection.py](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/blob/6ee9b3ec9442680fbd52345f007fbe477c5eb5bd/Stores146R3/verify_projection.py) независимо исполняет эти команды на синтетических строках, сопоставляет cursor.description, семь полей и DisplayName/FullName/GetCaption с фактическими объектами. SQLite в памяти, dbo убран, TOP перенесён в LIMIT, функция действующих лиц замещена только при Day=NULL.

- У A два Zulu с порядком вставки 99,98, у B в том числе Alpha. На границе 1 отображается 98, контрольный 99. Для лимита 6 позиции 98,99,93,94,6501,92 и контрольный 95. Расширенный список и разрешение ID согласованы. У 94 пустые части и 21 знак подстановки FullName. 96 не разрешён по типу, 97 исключён без запроса по ID.
- В 11 новых командах по отдельности проверены три замены в памяти, исходные команды и ожидания не трогались. Склад вместо IBAN выявлен в 9 случаях, пустой IBAN в 8. У 92 ожидался RX, получены Dock либо пустая строка. Удаление Keeper выявлено в трёх списках, на отсечке получены 93,94 вместо 98,99. Все три отрицательных контроля обнаружены, исходный набор прошёл.

### S06/G1 · синхронизация

На базе без изменений SingleTotalAcrossPages прошёл отдельно 1/1 и в профиле 192/192. В [HeldFirstRead](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/blob/6ee9b3ec9442680fbd52345f007fbe477c5eb5bd/Stores146R3/StoreR3PagingTests.cs) для того же экземпляра G1 задержан первый ответ через ScriptedConnection.Respond. Доступ к закрытым полям тестовой фикстуры через reflection только для установки задержки и наблюдения. Штатные строки очереди не менялись.

До исправления одна команда, рендеры 1→5, показана загрузка и 0 строк. Тест уже завершился ошибкой в Check, ожидал 50 строк. После замены Click на await ClickAsync — те же 1→5, 1 команда и 0 строк, проверка ожидает. После освобождения исходные проверки первой страницы видят 50 строк. Всего 7 команд с началом 1,1,1,6,1,1,1, итог 5 строк из 8 и один счётчик. Все 23 строки Assert и вызовов Check сохранены. Подтверждена проверка до окончания чтения. Отдельный исторический сбой при пустом журнале не воспроизведён, нельзя утверждать ту же причину. Recalculate проверяет 101→100 с ID 51–100, повторную потерю страницы, предупреждение и следующий поиск с 4 строками. При каждом непустом результате ровно один актуальный счётчик.

### Ведомость и воспроизведение

[Обезличенные доказательства](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/blob/6ee9b3ec9442680fbd52345f007fbe477c5eb5bd/Stores146R3/evidence.json) содержат список методов с кратностью в профиле и общем TRX, хеши, переходы по случаям, исходные версии и команды с параметрами. Для старого R2 171+2=173, для R3 194+2=196. Остаток в обоих наборах — PersonDossierP15Tests.StoresKeepGroupsAndRecordIds и ClayGridG1ConsumerTests.LocalPagesAndSelection по одному. Все имена и случаи профиля найдены в общем наборе с той же кратностью. check.py proof повторён по 15 парам #150, 17 парам #150 R2 и отдельно одной паре фикстуры R3. Все 33 команды с кодом 0. Хеши неизменных тестов сверены отдельно от различия G1. Для повторения без SDK:

```powershell
$r='tests/Clayzor.Lib.Web.Controls.Tests/Stores146R3'
python -X utf8 -I "$r/verify_projection.py" "$r/evidence.json"
```

- dotnet build Clayzor.sln -c Release --no-restore -m:2 — 176 предупреждений, 0 ошибок, код 0. Контролируемый before.trx 2 прошли и 1 упал, код 1. После синхронизации after.trx 5/5, код 0. Фильтры профиля и G1 из записи #146, dotnet test -c Release --no-build. Профиль 196/196, G1 285/285, общий FullyQualifiedName!~Browser 3764/3764, коды 0. Пропущенных 0. Сохранены все 3760 имён базы. Прогоны пересекаются.
- scan 20 файлов, ошибок 0, UI24/25/26 проверены bUnit. contract 25/25, budget расчётный, Node 54/54. Все коды 0. На focus.trx обе модели #145 71 и 34+8, #146 154, #150 6, R2 75 и R3 11, коды 0. Вывод проверки из JSON совпал с TRX. SQL Server, процедура, права, триггеры, браузер и геометрия открыты. Артефакты C:\ClayzorPackages\Promts\Clayzor_Continue_20261224\Codex\result-146-R3-20261224. Следующий шаг — независимое ревью обеих сдач. Не начинать S07 или слияние.

### Сравнение main тестов

- [Clayzor.Lib.Web.Controls.Tests](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/compare/c9e473cc2def8a730388cb78230465ba87536f0e...6ee9b3ec9442680fbd52345f007fbe477c5eb5bd) — c9e473cc2def8a730388cb78230465ba87536f0e → 6ee9b3ec9442680fbd52345f007fbe477c5eb5bd

## 24.12.2026 — [#150 R3](https://github.com/Postnn/Clayzor/issues/150#issuecomment-8030075348), S03/S04

Начало 13:58:24 МСК. База main 7aa6ef757d3e6c6db687e5d6a77923c8150ae932. Следующая сдача отдельно по #152. Правила #151 сохранены. Здесь не менялись D1/D2, сигнатуры, HowSearch, форматы настроек и сортировка.

- Entities/Stores/StorePreferences.SaveAsync повторно получает подтверждённое имя после Employee.GetCurrentAsync и до ExecuteAsync на том же соединении. При несовпадении имени, отсутствии подтверждения или смене сотрудника второй INSERT не отправляется. Публичный контракт и DALC не менялись.
- Stores/Components/Pages/Search.razor, OpenAsync сбрасывает адрес после SqlException только для текущей ревизии. Запись не повторяется. Компонент не пересоздаётся.
- Store150RouteTests.cs и новый Store150RouteTests.R3.cs. В PrincipalAfterSelect SQL возвращает сотрудника 54 даже при отказе. После Text=FIRST на 54/11 и до второго INSERT отдельно менялись IsAuthenticated при прежнем имени, пустая identity и другое подтверждённое имя. До исправления во всех трёх случаях был также INSERT Checked=Manager,Text. Теперь остаётся только FIRST. Проверены ввод B до освобождения, отсутствие его выдачи при отказе, запоздалый вызов, повторное открытие 54/12 и следующий поиск. Контроль без смены личности сохраняет FIRST → Checked → B один раз.
- SameAddressRetry проверяет по отдельности сбой Employee и SELECT настроек на 12. При двух повторных событиях NavigationManager проходит одно успешное открытие, нет автоматического повтора или DML. LateOpeningError удерживает настройки 11. Вызов 12 с Search=NEW проходит без занятого канала профиля. Поздняя ошибка 11 не сбрасывает новый адрес или его выдачу, следующая команда NEXT принята.
- before.trx 11 успешных и 5 падений, код 1. after.trx 16/16, код 0. Фильтр FullyQualifiedName~Store150RouteTests. Пять отдельных check.py proof, код 0, SHA обоих файлов одинаковы между прогонами. Release Clayzor.sln --no-restore -m:2, 224 предупреждения, ошибок 0. dotnet test tests/Clayzor.Lib.Web.Controls.Tests -c Release --no-build. Профиль из #146 сначала 202/203, код 1. Pending(error) строка 70 получила пустой список кнопок после синхронного Find до удержания повторного чтения. Отдельно 4/4, повтор 203/203, G1 285/285, общий без Browser 3771/3771, коды 0, пропусков 0. Причина первичного сбоя не установлена. Наборы пересекаются.
- scan 23 файла без ошибок, UI24/25/26 проверены bUnit. contract 25/25, budget расчётный, Node 54/54. Все шесть моделей на свежем TRX — 71, 34+8, 154, 6, 75 и 11 с тремя контрольными мутациями, коды 0. SQL Server, триггеры, фактические права, процедура, браузер и геометрия открыты. Рабочих записей нет. Материалы, точные команды, фильтры, хеши и TRX в C:\ClayzorPackages\Promts\Clayzor_Continue_20261224\Codex\result-150-R3-20261224.

### Сравнения main

- [Clayzor.Lib.Entities](https://github.com/Postnn/Clayzor.Lib.Entities/compare/f895169bd75567c022aabe1df89d74db9a394548...f30c396f25120a50d495bdecc38c554db0bbaf51) — f895169bd75567c022aabe1df89d74db9a394548 → f30c396f25120a50d495bdecc38c554db0bbaf51
- [Kesco.App.Web.Stores](https://github.com/Postnn/Kesco.App.Web.Stores/compare/a5f0defe25c89702219097b22a27aa1b6a265a42...37b8e8bf5fbc62b2e7102cdbce7fbff767616920) — a5f0defe25c89702219097b22a27aa1b6a265a42 → 37b8e8bf5fbc62b2e7102cdbce7fbff767616920
- [Clayzor.Lib.Web.Controls.Tests](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/compare/6ee9b3ec9442680fbd52345f007fbe477c5eb5bd...76732fc8d503222eef2c34c90fe58e3323fff4a9) — 6ee9b3ec9442680fbd52345f007fbe477c5eb5bd → 76732fc8d503222eef2c34c90fe58e3323fff4a9

## 24.12.2026 — [#152](https://github.com/Postnn/Clayzor/issues/152), реализация [восьми решений #151](https://github.com/Postnn/Clayzor/issues/151)

База main f642e0be85cdf760a656057013f984411cd58ccd. Начало 14:03:37 МСК. Следующая сдача только #146 R4. Локальные материалы C:\ClayzorPackages\Promts\Clayzor_Continue_20261224\Codex\result-152-20261224. [Тесты, старый клиент и проверяемые команды](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/tree/1abdf01dcc9362ee9f17f426ef5e41e3bc1b628e/Stores152).

### Изменения

- §1. StoreSearchEntry.CheckTextConflict вызывается до Employee и в Parse. Холодный Search=pear&StoreSrchText=plum не делает SQL, сообщение называет оба ключа и не отражает значения. На открытой форме прежняя кнопка не работает после отказа, следующий CLID 12 готов. StoreConditions.Read сохраняет приоритет явного текста над подсказкой.
- §2. Убран только прежний отказ StoreManager=7 с StoreSrchExceptions=42. Этот единственный случай из BadSearch переведён в положительный по решению владельца. Проверены повторы, объединение двух списков, повреждённые коды и страницы. На 41/7,42/7,43/9,44/NULL остаётся 41 с COUNT 1. При исключении обоих результат пуст. При добавлении 45/7 страницы по одной строке дают 41 и 45, COUNT 2.
- §§3,5. StoreConditions.Valid также сообщает день для StoreActual=0/1. Проверены все активные режимы без даты, явная пустая дата, обе NULL и день 29.02.2028. Уточнено предупреждение в Search.razor о возврате сохранённых настроек при следующем открытии. Нет записи при локальной очистке, сохранена одна отдельная запись Results=5.
- §4. Строгий отбор не расширен. На контрольном наборе предыдущая перегрузка выпуска до миграции давала −812,−811,821,822. Оба действующих вызова для −2 дают −812,821. Подбор сохраняет также 820. Сверены G1, Search, StoreDepartmentSelect и Snapshot/Change. В подключённых продуктах обнаружен вызов нового ReadAsync в Stores/Search, StoreScope в StoreDepartmentSelect и StoreSelectDataSource, создание StorePreferences в StoreUserContext. Внешние потребители старых методов неизвестны.
- §6. В Entities/Stores/StoreLookup.cs восстановлены StoreScope.ctor(8) и Deconstruct(8) с исходными именами и порядком. Сохранены 12 аргументов и их деконструкция. Необязательные значения остаются у полного конструктора, поэтому вызов с тремя аргументами не двусмыслен. В StorePreferences.cs добавлен точный .ctor(2) с отказом записи без principal, сохранён .ctor(3). Snapshot снова сравнивает ключи чтения OrdinalIgnoreCase, перечень записи не расширен.
- §7. В SQLQueries.cs изменены только четыре элемента StoreSortFields для места, хранителя, распорядителя и подразделения. Используются исходные представления и таблица мест. CONVERT(nvarchar(max),...) до ISNULL сохраняет длину подписи и не укорачивает запасной ключ. N'#' и nvarchar(11) вмещают знак и десять цифр int. CASE сохраняет NULL при отсутствии ссылки независимо от настройки конкатенации. Конструкции доступны SQL Server 2008 R2. Фактические типы на стенде, collation, стоимость сортировки и планы не проверены. В SQLite BINARY на четырёх строках результат 2,1 / 4,3. В расширенной фикстуре модели 4 ключа × 2 направления × размеры 1 и 2. Совпали ID, повторные подписи, NULL, повтор 999, COUNT и дополнительный ID. Возврат прежнего выражения в памяти обнаружен для каждого варианта.
- §8. HowSearch=1 сохранён. Mask пройден на синтетике, поведение самой процедуры не подтверждено.

### Старые клиенты

Исходник Legacy.cs.txt и client.ps1. Скрипту передаются каталоги сборок тестов Build и Load, новый Out и затем тот же Out с -Reuse -Modern. Изолированная БД на ScriptedConnection. Reflection только для тестового подключения, вызовы клиентских API прямые. Состав исходников и бинарные SHA в [evidence.json](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/blob/1abdf01dcc9362ee9f17f426ef5e41e3bc1b628e/Stores152/evidence.json). Первой пробной копии не хватало runtimes для SqlClient, добавлено копирование runtime-библиотек. До исправления клиент из e9f72d3 давал MissingMethodException на двухаргументном StorePreferences. До запуска исправленной версии не меняли байты клиента.

- Клиент против Entities dc004dd36b1e390bcdc66244bfeb2ab0d7a7a3e8 и DBSelect cf6e3eb025721fc391d406650b4cd106420b6cbb, SHA256 e961106c9b8249cb8e42f0d3c1667e7bdf51f785e4f01f216cd7966cd1c4198d. Старая сборка в изолированной копии без git metadata имеет информационную версию 1.0.0. Проверены оба конструктора через старый бинарный вызов, восемь выходных значений, обе формы регистра LOCAL, ноль записей новым .ctor(2). Старый исходник также скомпилирован заново против исправленной библиотеки. Вызовы с обоими поколениями и проверка метаданных прошли.
- Дополнительный клиент DirectoryOnly против доступного локально исторического main Entities 6450b2469e3cab007810025a5d2fd8e8e13afcdc до ночной реализации, SHA256 f6d018bc4f3c5b01b6f6909c2916aef020c4f740e17ebe3876ab922fa94d8d49. SHA 4d7a986 из примера #152 отсутствует в локальной истории main. Ветку kimi не получали. Сравнение по реальным Dapper-командам старого и нового бинарных вызовов см. §4.
- После коммита те же два клиентских DLL повторно запущены без пересборки. В обоих процессах загружена Entities 1.0.0+e75fbe47dfeb91a037512034dbddd63d0f0faa6c SHA256 003469c427a1390a8f08988267117a7c857ac4199ed78eecb869e87df3b462de. DBSelect 1.0.0+231a8379187c6e1393675e3d1ff5f59f4d022a33 SHA256 3a87604a41c8168a4d5dc90b8263c823070e8620b3ce9e68ab853e608593d311. Команды и результаты совпали с прогоном до записи SHA в метаданные DLL.
- В ExpandAsync при 499 и 500 без потерь, при 501 старая версия даёт первые 500, новая отклоняет неполный результат. Проверены делегат, штатный источник с подменным подключением, исключение ID 3, отмена и ошибка. DBSelect не изменён. Владельцу согласовать требования к внешним бинарным клиентам при переполнении. Новым потребителям рекомендуется ExpandPageAsync с HasMore.

### Проверки

До изменений 8/23, 15 падений, код 1. После 23/23, код 0. На неизменённых Store152Tests и Store152Routes подтверждены 15 переходов proof. В их числе четыре случая пересечения и четыре связанных сортировки с целевыми ожиданиями #151. Прежняя строка BadSearch не использована как proof. dotnet build Clayzor.sln -c Release --no-restore -m:2 — 222 предупреждения, 0 ошибок. dotnet test tests/Clayzor.Lib.Web.Controls.Tests -c Release --no-build. Профиль 225/225, G1 285/285, общий без Browser 3793/3793, коды 0, пропусков 0. Точные фильтры в commands.txt, наборы пересекаются.

UI 1.2 scan 23 файла без ошибок, UI24/25/26 покрыты bUnit. contract 25/25, budget расчётный, Node 54/54. Модели на focus.trx с --151 для новых требований: 71, 34+8, 154, 6, 75, 11. Проверка Stores152/verify152.py на новых командах 80+5, коды 0, вывод на JSON совпал. Исходные R2 и R3 повторены без флага на неизменённых исторических JSON, 75/75 и 11/11. Исторический и текущий порядки имеют отдельные строгие ожидания. SQL Server, триггеры, права, процедура, браузер и геометрия открыты. Независимая приёмка впереди.

### Сравнения main

- [Clayzor.Lib.Entities](https://github.com/Postnn/Clayzor.Lib.Entities/compare/f30c396f25120a50d495bdecc38c554db0bbaf51...e75fbe47dfeb91a037512034dbddd63d0f0faa6c) — f30c396f25120a50d495bdecc38c554db0bbaf51 → e75fbe47dfeb91a037512034dbddd63d0f0faa6c
- [Kesco.App.Web.Stores](https://github.com/Postnn/Kesco.App.Web.Stores/compare/37b8e8bf5fbc62b2e7102cdbce7fbff767616920...57112490a8eb773fc1960ec7f9ec3960dcc7badb) — 37b8e8bf5fbc62b2e7102cdbce7fbff767616920 → 57112490a8eb773fc1960ec7f9ec3960dcc7badb
- [Clayzor.Lib.Web.Controls.Tests](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/compare/76732fc8d503222eef2c34c90fe58e3323fff4a9...1abdf01dcc9362ee9f17f426ef5e41e3bc1b628e) — 76732fc8d503222eef2c34c90fe58e3323fff4a9 → 1abdf01dcc9362ee9f17f426ef5e41e3bc1b628e

## 24.12.2026 — [#146 R4](https://github.com/Postnn/Clayzor/issues/146#issuecomment-8030115474), контроль проверенного состава #152

База main 45110fb9469c0151d66294d7cb44b29275b8cbe8, начало 14:15:12 МСК. В продукте изменений нет. Только ожидание трёх действий внутри [SizeBoundary](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/blob/007384f09aca85109def2c3e9698521a8a71f4a5/StoreSearchFormTests.cs#L144) и новые [фикстуры R4](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/tree/007384f09aca85109def2c3e9698521a8a71f4a5/Stores146R4). Общие FindStores и Next, намеренные пересечения, Users, прежние тесты других модулей, продукт и исторические JSON не изменены.

### Воспроизведение SizeBoundary

[probe.ps1](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/blob/007384f09aca85109def2c3e9698521a8a71f4a5/Stores146R4/probe.ps1) выносит стенд и метод из текущего файла в отдельную временную сборку с исходным именем. Для повторения красного результата в изолированной копии взять StoreSearchFormTests.cs из 1abdf01dcc9362ee9f17f426ef5e41e3bc1b628e. Для зелёного взять 007384f. Обе копии используют одну сборку Stores и одинаковые Hold.cs.txt, probe.ps1 и ожидания. Первичная подготовка копии не включила вспомогательный Actor, ошибку компиляции исправили до сравнения. Проверены размеры 1,2,3,4,6,7,8,9,999. Временный транспорт удерживает третий ответ, то есть именно второй поиск после выдачи 11 и изменения размера. Диагностические вставки не входят в рабочий код.

Для 999: рендер 53, 2 команды, 11 строк. При удержании рендер 57, 3 команды, диапазон 1–999, 11 строк, один счётчик. До исправления проверка успевала завершиться с Expected 9, Actual 11. После перехода на await ClickAsync до освобождения ожидает ответ. Рендер 62, по-прежнему 3 команды, 9 строк, ровно один «Всего: 9 записей». Для размера 3 после освобождения три строки на странице, общее 9. Далее в исходном Check проверены страница 2 и Start/Finish 4–6, всего четыре команды. Пропусков и новых повторов нет. Зафиксирован механизм гонки, точная причина первоначального случайного сбоя из старого TRX отдельно не доказана.

Контроль red.trx 0/9, код 1. green.trx 9/9, код 0. check.py proof для каждого случая отдельно — 9 переходов, коды 0. Исторический сбой Users.LocalPagesAndSelection в stores.trx #150 R2 был тайм-аутом проверки пустой очереди. В изоляции, verified, G1, общем #150 R2 и последующих наборах с этим тестом, включая R4, статус Passed. Причина тайм-аута не установлена. Никаких изменений Users или отключения параллелизма.

### Ведомость по [решениям владельца #151](https://github.com/Postnn/Clayzor/issues/151) на [составе #152](https://github.com/Postnn/Clayzor/commit/45110fb9469c0151d66294d7cb44b29275b8cbe8)

| § и вход | Реализация и проверка | Факт и остаток |
|---|---|---|
| 1. [Search=pear и StoreSrchText=plum](https://github.com/Postnn/Clayzor/issues/151) | [CheckTextConflict](https://github.com/Postnn/Kesco.App.Web.Stores/blob/57112490a8eb773fc1960ec7f9ec3960dcc7badb/Services/StoreSearchEntry.cs#L42), [OpenAsync](https://github.com/Postnn/Kesco.App.Web.Stores/blob/57112490a8eb773fc1960ec7f9ec3960dcc7badb/Components/Pages/Search.razor#L174), [ColdConflict](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/blob/1abdf01dcc9362ee9f17f426ef5e41e3bc1b628e/Stores152/Store152Tests.cs#L83) и [переход](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/blob/1abdf01dcc9362ee9f17f426ef5e41e3bc1b628e/Stores152/Store152Routes.cs#L9) | До обоих SQL-каналов отказ с двумя ключами без значений. Старый callback не работает, следующий 12 открывается. Проверен Router без браузера. |
| 2. [7/42](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/blob/1abdf01dcc9362ee9f17f426ef5e41e3bc1b628e/Stores152/Store152Tests.cs#L101) | [Разбор](https://github.com/Postnn/Kesco.App.Web.Stores/blob/57112490a8eb773fc1960ec7f9ec3960dcc7badb/Services/StoreSearchEntry.cs#L55), [Manager](https://github.com/Postnn/Clayzor.Lib.Entities/blob/e75fbe47dfeb91a037512034dbddd63d0f0faa6c/SQLQueries.cs#L175), [Excluded](https://github.com/Postnn/Clayzor.Lib.Entities/blob/e75fbe47dfeb91a037512034dbddd63d0f0faa6c/SQLQueries.cs#L225), [страницы](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/blob/1abdf01dcc9362ee9f17f426ef5e41e3bc1b628e/Stores152/Store152Tests.cs#L129) | 41 из 41/7,42/7,43/9,44/NULL. При исключении 41 и 42 пусто. Добавление 45/7 даёт 41 и 45 по одной строке, COUNT=2. Одно прежнее ожидание отказа заменено положительным именно решением владельца. |
| 3. [День 29.02.2028](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/blob/1abdf01dcc9362ee9f17f426ef5e41e3bc1b628e/Stores146/Store146QueryTests.cs#L45) | [Valid](https://github.com/Postnn/Kesco.App.Web.Stores/blob/57112490a8eb773fc1960ec7f9ec3960dcc7badb/Services/StoreConditions.cs#L99), [AppliedDate](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/blob/1abdf01dcc9362ee9f17f426ef5e41e3bc1b628e/Stores152/Store152Tests.cs#L160) | Для 0–3 без ключа ID 101,107,131,137 / 103,109,113,127 / 107,109 / 103,107. Явная пустота во всех четырёх случаях даёт восемь. В режиме 4 только 101,137. На форме виден день открытия, включая StoreActual=0/1. Переход через реальную полночь не наблюдался. |
| 4. [Группа −2](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/blob/1abdf01dcc9362ee9f17f426ef5e41e3bc1b628e/Stores146/Store146QueryTests.cs#L162) | [Обе сигнатуры](https://github.com/Postnn/Clayzor.Lib.Entities/blob/e75fbe47dfeb91a037512034dbddd63d0f0faa6c/Stores/StoreDirectoryRow.cs#L26), [поиск](https://github.com/Postnn/Clayzor.Lib.Entities/blob/e75fbe47dfeb91a037512034dbddd63d0f0faa6c/SQLQueries.cs#L225), [подбор](https://github.com/Postnn/Clayzor.Lib.Entities/blob/e75fbe47dfeb91a037512034dbddd63d0f0faa6c/SQLQueries.cs#L43), [клиент](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/blob/1abdf01dcc9362ee9f17f426ef5e41e3bc1b628e/Stores152/Legacy.cs.txt) | До ночи −812,−811,821,822. Тот же ранний клиент с нынешней библиотекой и новая перегрузка дают −812,821. Подбор добавляет 820. Не расширять выдачу. Внешние потребители неизвестны. |
| 5. [LOCAL/COMMON](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/blob/1abdf01dcc9362ee9f17f426ef5e41e3bc1b628e/Store150Tests.cs#L133) | [SavePreferencesAsync](https://github.com/Postnn/Kesco.App.Web.Stores/blob/57112490a8eb773fc1960ec7f9ec3960dcc7badb/Components/Pages/Search.razor#L332), [Warning](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/blob/1abdf01dcc9362ee9f17f426ef5e41e3bc1b628e/Stores152/Store152Tests.cs#L173) | Последняя очистка только локально, сразу ноль DML, затем только Results=5. Предупреждение проверено целиком. 11→12→11 возвращает LOCAL/5, COMMON/50, LOCAL/5. Реальный триггер не проверялся. |
| 6. [Старый бинарный клиент](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/blob/1abdf01dcc9362ee9f17f426ef5e41e3bc1b628e/Stores152/client.ps1) | [StoreScope](https://github.com/Postnn/Clayzor.Lib.Entities/blob/e75fbe47dfeb91a037512034dbddd63d0f0faa6c/Stores/StoreLookup.cs#L29), [StorePreferences](https://github.com/Postnn/Clayzor.Lib.Entities/blob/e75fbe47dfeb91a037512034dbddd63d0f0faa6c/Stores/StorePreferences.cs#L20), [ExpandAsync](https://github.com/Postnn/Clayzor.Lib.Web.DBSelect/blob/231a8379187c6e1393675e3d1ff5f59f4d022a33/Stores/StoreSelectDataSource.cs#L64), [метаданные и вызовы](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/blob/1abdf01dcc9362ee9f17f426ef5e41e3bc1b628e/Stores152/Store152Tests.cs#L27) | На #152 без пересборки старого клиента вызваны .ctor и Deconstruct(8), .ctor(2), чтение по разному регистру и запрет записи без principal. R4 повторяет проверки исходных вызовов, 12/8 и 3/2, сверяет бинарные свидетельства #152. При 501 изменённый в прошлом отказ вместо тихой обрезки остаётся вопросом координации. У новых вызовов есть HasMore. |
| 7. [1→999, 2→NULL, 3→Alpha, 4→999](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/blob/1abdf01dcc9362ee9f17f426ef5e41e3bc1b628e/Stores152/verify152.py) | [StoreSortFields](https://github.com/Postnn/Clayzor.Lib.Entities/blob/e75fbe47dfeb91a037512034dbddd63d0f0faa6c/SQLQueries.cs#L79), [Missing](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/blob/1abdf01dcc9362ee9f17f426ef5e41e3bc1b628e/Stores152/Store152Tests.cs#L197) | Место, хранитель, распорядитель и подразделение при ASC дают 2,1 / 4,3. В шести строках стык для ASC 2,6 / 1,4 / 3,5, для DESC 3,5 / 1,4 / 2,6. Размеры 1 и 2, COUNT, ID и возврат старого выражения проверены. Сравнение SQLite BINARY не подтверждает collation SQL Server. |
| 8. [North и 0445](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/blob/1abdf01dcc9362ee9f17f426ef5e41e3bc1b628e/Store150FaceTests.cs#L50) | [StoreLookup.ReadAsync](https://github.com/Postnn/Clayzor.Lib.Entities/blob/e75fbe47dfeb91a037512034dbddd63d0f0faa6c/Stores/StoreLookup.cs#L83), [PersonSearchQuery](https://github.com/Postnn/Clayzor.Lib.Entities/blob/e75fbe47dfeb91a037512034dbddd63d0f0faa6c/Persons/PersonSearchQuery.cs#L123) | В команде HowSearch=1, области/типы 3/4 и 1/0. В модели начало даёт 71, вхождение также 72. Для обычного хранителя по БИК совпадений нет. Семантика V4, реальная процедура и предел 1001 остаются открытыми. |


### Артефакты и границы

[Ведомость R4](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/blob/007384f09aca85109def2c3e9698521a8a71f4a5/Stores146R4/evidence.json) содержит хеши TRX и исходников, первичные исходы, статус Users, все методы профиля с кратностью, трассы девяти пар, команды и сведения о клиентах. Исходники #152 и исторические модели сопоставлены с закреплёнными blob ID. Состав профиля и общего набора совпал с #152. В #152 заменён только прежний отрицательный пример 7/42, в R4 изменено только ожидание кликов. Остальные выявленные ранее сбои и границы описаны в записях #150 R2/R3. Для проверки из опубликованного JSON:

```powershell
$t='tests/Clayzor.Lib.Web.Controls.Tests'
python -X utf8 -I $t/Stores152/verify152.py $t/Stores146R4/evidence.json
pwsh -NoProfile -File $t/Stores146R4/probe.ps1 -Out (Join-Path $env:TEMP ('stores-r4-'+[guid]::NewGuid()))
```

Release Clayzor.sln --no-restore -m:2, код 0, 176 предупреждений, 0 ошибок. dotnet test -c Release --no-build. Размеры + Users 10/10, профиль по фильтру #146 225/225 (111 методов), G1 285/285, общий без Browser 3793/3793, коды 0. Нет падений и пропусков в финальных прогонах. Наборы пересекаются. UI 1.2 scan 23 файла без ошибок, UI24/25/26 проверены bUnit, contract 25/25, budget расчётный, Node 54/54. На свежем TRX с --151 обе модели #145 71 и 34+8, #146 154, #150 6, R2 75, R3 11. Новая модель #152 — 80 команд текущего профиля и 5 сохранённых вызовов клиентов. Отдельно исторические R2 и R3 без флага на старых JSON — 75 и 11. Коды 0. Прямой запуск по R4 JSON дал тот же вывод. Проверка не подтверждает реальную БД, процедуру, права, collation, триггеры или геометрию. Каталог C:\ClayzorPackages\Promts\Clayzor_Continue_20261224\Codex\result-146-R4-20261224. Следующее действие — независимое ревью трёх сдач. Не начинать S07, слияние или развёртывание.

### Сравнение main

- [Clayzor.Lib.Web.Controls.Tests](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/compare/1abdf01dcc9362ee9f17f426ef5e41e3bc1b628e...007384f09aca85109def2c3e9698521a8a71f4a5) — 1abdf01dcc9362ee9f17f426ef5e41e3bc1b628e → 007384f09aca85109def2c3e9698521a8a71f4a5

## 24.12.2026 — [#152 R2](https://github.com/Postnn/Clayzor/issues/152#issuecomment-8031384628), смешанный поиск

База main 11575a1000200588f0ca5dc8fb862fc93a7e4c9a. Начало 14:34:01 МСК. По #151 §1 несовместимые прямые условия отклоняются в StoreSearchEntry.CheckTextConflict, вызываемом на входе формы до Employee и в Parse. В StoreConditions.Read и Text сохраняется исходное имя StoreSrchTextMode, без синтетического SearchMode. Прямой режим приоритетнее подсказки, одинаковые способы совместимы. Рабочие изменения ограничены этими двумя файлами Stores. Entities, SQLQueries.cs, DBSelect, общий API и политика ExpandAsync не менялись.

### S03-01, S06-01 и S06-03

- [Store152MixedTests и Store152MixedModes](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/tree/1341a74dc1a85bfa9c021877c4890784e9340702/Stores152R2). До исправления Search=pear со StoreSrchTextMode=23 или 24, в том числе с равным StoreSrchText=pear, показывал pear, режим и лишнее описание «Режим — Размер страницы». Parse принимал pear. Две команды DS_user и одна DS_person. В Dapper p0 был пуст, для числа 211 добавлялось OR по ID. На синтетических строках 211=(pear,A,B,C), 223=(plum,'',B,C) получены 223 у 23 и обе строки у 24 вместо 211. Для 211 и 23 в модель попали оба ID.
- Теперь отказ до обоих каналов, в сообщении названы Search и StoreSrchTextMode без значений. Проверены регистр, декодирование и 023. При переходе через Router нет предыдущей выдачи, прежний callback не выполняет запрос и не пишет. Следующий согласованный вход даёт %pear%. Разные прямые значения по-прежнему отклоняются. Обычный и равный pear, режимы 11 и 21, старый StoreHowSearch, обе подсказки и одиночные современные 23/24 проверены отдельно. Пустой Search не является обязательным словом. При прямой проверке пустоты старая подсказка ID не добавляет OR. Прямые несовместимые StoreHowSearch и StoreSrchTextMode дают отказ, совпадающие 0/17 и 1/15 допустимы.
- Одиночная современная семантика 23/24 не изменена. Остальные §§2–8 действуют по предыдущей сдаче. По §6 при 501 результате старый клиент ExpandAsync по-прежнему получает явный отказ. До решения владельца сохранять этот вариант и использовать ExpandPageAsync с HasMore в новых клиентах. Возврат усечённого массива старому клиенту требует отдельного согласования.

### Проверки

До правок первый набор 13/26, после добавления отдельных случаев способов поиска baseline.trx 13 прошли, 20 упали, код 1. После исправления after.trx 33/33, код 0. Для каждого из 20 Failed → Passed выполнен check.py proof, неизменность SHA256 обоих тестовых файлов проверена. [Обезличенные входы, состояние UI и команды с аргументами](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/blob/1341a74dc1a85bfa9c021877c4890784e9340702/Stores152R2/evidence.json). Имя тестовой identity заменено на synthetic. Модель отдельно исполняет захваченные команды каталога, не выдаёт их за реальную БД.

Из корня dotnet build Clayzor.sln -c Release --no-restore -m:2 — 178 предупреждений, 0 ошибок. dotnet test tests/Clayzor.Lib.Web.Controls.Tests -c Release --no-build. Фильтр новых тестов FullyQualifiedName~Store152Mixed. Профиль #146 258/258, G1 285/285, общий без Browser 3826/3826, коды 0, пропусков 0. Сохранены 3793 прежних имени. UI 1.2 scan 19 файлов, ошибок 0, сигналы UI24/25/26 проверены bUnit, contract 25/25, budget расчётный, Node 54/54. Все коды 0.

На свежем TRX по версии --151 модели #145 71 и 34+8, #146 154, #150 6, R2 75, R3 11 и #152 80+5 сохранённых вызовов. Исторические JSON R2/R3 и #152/R4 отдельно, все коды 0. Новая модель проверила 22 пары на baseline.trx и after.trx, отдельный запуск по JSON дал тот же вывод. Команда из тестового репозитория — python -X utf8 -I Stores152R2/verify_mixed.py Stores152R2/evidence.json. Каталог C:\ClayzorPackages\Promts\Clayzor_Continue_20261224\Codex\result-152-R2-20261224, фильтры в commands.txt. Наборы пересекаются. Настоящие SQL Server, триггеры, права, collation, процедура и браузер не проверены. Далее только #146 R5 на подтверждённой версии.

### Сравнения main

- [Kesco.App.Web.Stores](https://github.com/Postnn/Kesco.App.Web.Stores/compare/57112490a8eb773fc1960ec7f9ec3960dcc7badb...b8125eb5f30be3b68abe7d8bcba4872062bcbb2f) — 57112490a8eb773fc1960ec7f9ec3960dcc7badb → b8125eb5f30be3b68abe7d8bcba4872062bcbb2f
- [Clayzor.Lib.Web.Controls.Tests](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/compare/007384f09aca85109def2c3e9698521a8a71f4a5...1341a74dc1a85bfa9c021877c4890784e9340702) — 007384f09aca85109def2c3e9698521a8a71f4a5 → 1341a74dc1a85bfa9c021877c4890784e9340702

## 24.12.2026 · #154 · S07, S08, #153 и #146 R5 · независимое ревью OPEN

Основа main 10a76e3075eda3c136d0e4e3c130c52bcb251d58 уже содержит #152 R2. Сохранены начатые проверки R5. Работа #154 с 14:45 МСК, публикация модулей к 15:12. Условия #148, #151, #153 и #154. Только синтетика. Общая приёмка остаётся открытой.

### S07 · IMPLEMENTED на фикстуре

- S07-01. StoreSearchEntry → StoreQueryCatalog → StoreDirectoryRow.ReadSearchPageAsync → SQLQueries. Перед чтением каждой страницы проверяются Windows identity, сотрудник, роли, тип «Склады» и доступ. DS_user возвращает локализованные метаданные. Только серверная карта разрешает фиксированные предикаты до COUNT и ROW_NUMBER. Текст каталога не исполняется. Два условия AND дали 12,15 / 20,22 / 29, везде 5. Удаление одного добавляет 53 либо 51 и 52.
- S07-02/03. Неизвестный ID, неверный тип, смена сотрудника, отзыв разрешения или ошибка DS_user не расширили выдачу. При отказе на второй странице сетка снята, лишнего запроса DS_person нет. Повтор после восстановления успешен. Проверены русские и английские подписи.
- Реальный каталог BLOCKED. Нет утверждённых сопоставлений и правил доступа для рабочих ID. По умолчанию карта пуста, активное условие блокирует поиск. 801 и 802 существуют только в тестах.

### S08 · IMPLEMENTED в доступном объёме

- S08-01. Search.razor, Search.Filters.cs, StoreSearchEditor и локальный CSS. ClaySearchPage, 15 условий, режимы, множества, включение и зависимости, описание и очистка. До команды результатов нет. Проверены пустой ответ, 1 и 8 строк, единый счётчик, 12 колонок ClayGrid по SearchResult.xslt. Подписи без удаления строки при отсутствии связи. CLID по Search.aspx и разметке подбора — склады и условия 75, место 26, хранитель 15, распорядитель 16, ресурс 17. Это проверка назначения внутри формы. Внешнюю доставку не проверяли. Ссылка лица требует URI_person_form и доступную подпись, выбор договора требует DS_doc.
- S08-02. После правки старая сетка исчезает. Доставленные события кнопки лица с Detail 1 и 0 и старого пагинатора не вызвали JS или SQL. Enter поиска применил NEXT. Физический Enter на строке не проверен.
- S08-03. При удержании A на DS_user сняли условие, B на DS_person показал 2 строки до выхода A. Поздние данные и ошибка A не заменили B, далее C показал 4. Исключение 91 сохранено. Отдельно проверена последовательная очередь восстановления страницы.
- S08-04. Отмена настройки без записи. Применение записало видимость один раз. После повторного открытия скрыто описание, Name активно. Очистка оставила Manager 7 и исключение 91.
- S08-05. Сортировка на панели Stores, поскольку штатный порядок ключей ClayGrid не даёт нужного продвижения. Склад → IBAN → Склад дал DESC, ASC и КодСклада. При сокращении 101 → 57 восстановлена страница 2 с ID 51–57. Общие контролы не менялись.

### Совместимость и R5

ExpandAsync запрашивает 500 и возвращает возможный неполный массив, ExpandPageAsync запрашивает 501 и сообщает HasMore. Прежнее ожидание исключения заменено по #153. В Debug до изменения 4 падения Prefix из-за Take 501 и исключения, после 8/8 вместе с Limit. check.py proof подтвердил 4 перехода. SHA256 неизменного StoreExpandCompatibilityTests.cs 4E25E452592C22CD114C47295504B822EB6F0D33DF92287FC599335E22FEFD37. Проверены 0/499/500/501 после исключения 3. Прежний LegacyClient.dll E961106C9B8249CB8E42F0D3C1667E7BDF51F785E4F01F216CD7966CD1C4198D запущен через client.ps1 -Reuse без пересборки. При 499/500/501 оба транспорта дали первые 499/500/500 в том же порядке, отмена и отказ переданы.

R5. В Store150RecoveryTests.Pending ожидаем только окончание поисков 1, 5, 6 через BeginFind. Стенд probe.ps1 с неизменной вставкой Probe.cs.txt (SHA256 2D2475B09A4D3E7F01827509C1FD754B0AB7F3C49F9C41ADAFAA8ADB588A0E9F) дал 12 Failed → 12 Passed по check.py proof. До исправления при удержании первого ответа Last читал пустой набор, при 5/6 сетка ещё не появилась. После исправления во время удержания 0 строк и кнопок, диапазон 1–50, задача ждёт. После первого ответа 50 из 151 и 7 кнопок. В сценариях со сменой текста переход удержан до действия B, в current оставлено A. Для data/error/cancel/current проверены применимые сигналы отмены, 7/0/0/0 доставленных строк, ограничение 403, 401 и 402, шесть команд и C. Воспроизведено раннее чтение в тесте. Причина исторических падений Pending(error) и Users не установлена. Первый запуск подготовки стенда потребовал добавить SqlExceptionFactory в изолированную копию.

Независимые векторы четырёх FK, NULL, #10 и #2, равные подписи и повторы. 144 команды ASC/DESC с размерами 1 и 2 проверены по ID, COUNT и порядку. Подмена кода, константа, чужая связь в подзапросе и прежний ключ в памяти дали код 1 каждая по всем четырём полям, исходный вариант 0. [Обезличенная ведомость, команды, хеши, трассы и кратности](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/blob/18e059feee2dada9338d480a9bbcc8eb6f1006c7/Stores146R5/evidence.json). Из каталога тестов python -X utf8 -I Stores146R5/verify_related.py Stores146R5/evidence.json и аналогично Stores154/verify154.py. Вывод совпал с TRX. После тестового 6d549e5 добавлена только ведомость.

### Итоговый состав

- dotnet build Clayzor.sln -c Release --no-restore -m:2, код 0, 222 предупреждения, ошибок 0. dotnet test tests/Clayzor.Lib.Web.Controls.Tests -c Release --no-build. Stores 286/286, G1 285/285, общий 3854/3854, коды 0, пропусков нет. Сохранены все 3826 прежних случаев. Совпала кратность 133 методов профиля в общем наборе. Наборы пересекаются.
- Фильтры соответственно `FullyQualifiedName~Tests.Store&FullyQualifiedName!~Browser|FullyQualifiedName~ClayGridG1ConsumerTests`, `(FullyQualifiedName~ClayGrid|FullyQualifiedName~StoreG1PaginationTests|FullyQualifiedName~StoreSearchFormTests|FullyQualifiedName~PersonSearchFormTests)&FullyQualifiedName!~Browser`, `FullyQualifiedName!~Browser`.
- Первичные адресные S07 20/20, S08 22/22. Расширенный запуск 44/45, Modes искал родителя вне разметки компонента bUnit. Исправлена адресация списков, ожидания сохранены, Modes прошёл. UI 1.2 scan 32 файла, 0 ошибок. UI24/25/26 сверены по пагинации и перекрытию, UI04 очистка проверена в bUnit, фактический фокус открыт. Contract 25/25, budget расчётный 360/1280/1920, Node 54/54, коды 0.
- Модели --151 на focus.trx по #145 71 и 34+8, #146 154, #150 6, R2 75, R3 11, #152 80 и 5 сохранённых вызовов, mixed 22 пары. Исторические JSON R2/R3 и #152/R4 отдельно. Все коды 0. SQLite BINARY не подтверждает collation SQL Server.
- C:\ClayzorPackages\Promts\Clayzor_Continue_20261224\Codex\result-154-20261224 содержит commands.txt, TRX, files.csv и рабочий пакет с Checks, Progress и evidence/S07.md, S08.md. verify.py код 0, 104 проверки в реестре. Общий check.py audit код 2, формат Stores не содержит Interfaces.csv. Не заявляем --ready.
- На localhost:5026 процесс 7688 из этой копии Release, Stores 21ebfc3, Entities 3ba450e. Подтверждён слушатель. Браузер, фокус, раскладка, реальные справочники, роли, SQL Server и окна остаются открыты. Следующий шаг — независимое ревью #154. S09, merge, синхронизация веток и развёртывание не начинались.

### Сравнения main
- [Clayzor.Lib.Entities](https://github.com/Postnn/Clayzor.Lib.Entities/compare/e75fbe47dfeb91a037512034dbddd63d0f0faa6c...3ba450e36ecb5ddb1e534f721c45ee7b563b9aa3) — e75fbe47dfeb91a037512034dbddd63d0f0faa6c → 3ba450e36ecb5ddb1e534f721c45ee7b563b9aa3
- [Clayzor.Lib.Web.DBSelect](https://github.com/Postnn/Clayzor.Lib.Web.DBSelect/compare/231a8379187c6e1393675e3d1ff5f59f4d022a33...f28f3572f3dd747e71631bd38ffa19b8f5f3b15b) — 231a8379187c6e1393675e3d1ff5f59f4d022a33 → f28f3572f3dd747e71631bd38ffa19b8f5f3b15b
- [Kesco.App.Web.Stores](https://github.com/Postnn/Kesco.App.Web.Stores/compare/b8125eb5f30be3b68abe7d8bcba4872062bcbb2f...21ebfc3158180091062a5a767579a9b47d7d5424) — b8125eb5f30be3b68abe7d8bcba4872062bcbb2f → 21ebfc3158180091062a5a767579a9b47d7d5424
- [Clayzor.Lib.Web.Controls.Tests](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/compare/1341a74dc1a85bfa9c021877c4890784e9340702...18e059feee2dada9338d480a9bbcc8eb6f1006c7) — 1341a74dc1a85bfa9c021877c4890784e9340702 → 18e059feee2dada9338d480a9bbcc8eb6f1006c7

## 24.12.2026 · #154 R2 · адресное ревью трёх P1 · OPEN

По [заданию R2](https://github.com/Postnn/Clayzor/issues/154#issuecomment-8034317476) и #153. Старт 16:27 МСК с чистого 7ad2b3ec. Изменены только Stores и профильные тесты. #152 R2, ExpandAsync и #146 R5 отдельно не пересдавались.

### Поведение на форме

- P1-1 · 83064c8. StoreConditions сохраняет приоритет прямого непустого Query, затем непустого профиля, затем подсказки. Явный пустой прямой ключ отклонён. В CLID 11 при 801,802 в активном профиле и подсказке 802 получены обе подписи, флаг и ID 12,15 / 20,22 / 29 с COUNT 5. Прямой 802 и подсказка без профиля дали 12,51 / 15,20 / 52,22 / 29 с COUNT 7. Проверены Parse, ClayGrid, описание и команды после Dapper.
- При раскрытии панели потеря 802, другой тип или SqlException снимают выдачу и старое поколение. Ошибка и повтор доступны и для обязательного Query. Сохранённые события ссылки, сортировки и страниц не открыли окно, не записали настройки и не добавили запросов складов. После восстановления выполнен один корректный поиск. В LateRefresh B без Query завершился во время удержания A, поздняя ошибка A не убрала выдачу B, далее принят C.
- P1-2 · 04ad3cc. Время снято при входе через TimeProvider. Галочка активирует режимы 0–3 с днём открытия при отсутствии ключа. Проверены переход через полночь, дата контрола, описание, параметры SQL и повторное открытие. В SQLite на 29.02.2028 режим 0 дал 101,107,131,137 из 8. Сохранённое выключенное 28.02 восстановлено, явная пустота оставила 8, режим 4 оставил 101 и 137.
- P1-3 · 1a216ee. Снимок значений записывается по одному ключу штатной сессией. При замене Query распорядителем сначала StoreSrchManager=71 и режим, далее StoreSrchChecked=Manager, только затем очистка Query. Для режима наличия режим предшествует очистке старого значения. При удержании DML другой экземпляр открывал тот же CLID до применения или после применения с потерей ответа. Пригодны как старое, так и новое состояние. При неизвестном исходе повторного DML нет, восстановление через новое открытие. Сохранены проверка сотрудника перед каждой записью и наследование #151 §5. Повреждённые активные Manager и Query без ID блокируют вход. Реальные триггеры не проверялись.
- P2 · 0edfe0b. Изменение распорядителя сбрасывает старый ID подразделения и оставляет режим 3 или 4. С прежним ID и без него одинаковые IS NOT NULL и IS NULL.

### Проверки и ограничения

Первичный Debug 8/26. После исправлений в расширенном наборе 47/54. У семи тестов профильной записи оказалась общая ошибка фикстуры, одна строка объединяла лицо 71 и подразделение 80. Разделены ответы транспортов, добавлены две точки отказа. С неизменной тестовой DLL SHA256 0E13ADDC0CDAE21F7FCD1936DF893299D6D6B71DA88A5632D3B18D8094A379D9 и одинаковыми ожиданиями на сохранённой Release DLL 21ebfc31 в изолированной копии 11/28 (код 1), на исправленной Debug DLL 28/28 (0). check.py proof подтвердил 17 переходов, включая 4 для Query, 5 для Valid, 6 для записи и 2 для зависимости. Отдельно 3/3 защиты профиля. [Ведомость, хеши, порядок DML и синтетические команды](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/blob/a6cea969609be041073f8aa4f44ab68673d8a1b6/Stores154/repair-evidence.json).

Итоговый dotnet build Clayzor.sln -c Release --no-restore -m:2, 178 предупреждений, 0 ошибок. dotnet test tests/Clayzor.Lib.Web.Controls.Tests -c Release --no-build. Те же три фильтра, что в #154. Stores 317/317, G1 285/285, общий без Browser 3885/3885, все коды 0, пропусков 0. Сохранены 3854 прежних случая. Наборы пересекаются. UI 1.2 scan 23 файла, ошибок 0. UI04 и UI26 сверены по очистке и задержкам, UI24/25 по G1 и сокращению выдачи. Contract 25/25, budget расчётный, Node 54/54. Модели #146, #150, #146 R2, S07 и Stores154/verify_repair.py на focus.trx, коды 0. Материалы и фильтры в C:\ClayzorPackages\Promts\Clayzor_Continue_20261224\Codex\result-154-R2-20261224. После d942a07 добавлена только ведомость.

Release Stores 0edfe0bd запущен на localhost:5026, PID 10080. Подтверждён слушатель. Рабочая карта Query пуста. Реальные SQL Server, каталог, права, триггеры, внешняя доставка и возврат CLID 75/26/15/16/17, физический Enter, фокус и геометрия BLOCKED. Далее независимое ревью P1-1…3. S09 и merge не начинались.

### Сравнения main
- [Kesco.App.Web.Stores](https://github.com/Postnn/Kesco.App.Web.Stores/compare/21ebfc3158180091062a5a767579a9b47d7d5424...0edfe0bd1ff7b93264e2d772e619c947b5ed9c83) — 21ebfc3158180091062a5a767579a9b47d7d5424 → 0edfe0bd1ff7b93264e2d772e619c947b5ed9c83
- [Clayzor.Lib.Web.Controls.Tests](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/compare/18e059feee2dada9338d480a9bbcc8eb6f1006c7...a6cea969609be041073f8aa4f44ab68673d8a1b6) — 18e059feee2dada9338d480a9bbcc8eb6f1006c7 → a6cea969609be041073f8aa4f44ab68673d8a1b6

## 24.12.2026 · GOAL 01 · #158 · S09–S18 · передача на независимую проверку

Начало 17:27 МСК. Рабочее место C:\CLAYZOR-CODEX\Clayzor. С чистого 782e4d1d выполнен только fast-forward до b116f93697112774308dedf919256c2f7cfcaf37. Перед правкой проверены main и 16 gitlink, включая Controls 22943d74. Активное задание #158 и решение #153. Отдельных пересдач S03–S08 не было. Следующий шаг — сверить десять этапов в пределах изолированного транспорта, не переходить к S19.

### Реализация и проверка

Статус IMPLEMENTED в изолированном контуре по всем десяти этапам. Открытых блокеров в проверенных сценариях 0. Это не разрешение на рабочую запись или выпуск. [Ведомость, наблюдения по 49 ID, хеши, команды](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/blob/331c7df55739c82ef9b1aad248c6805628d50edb/Stores158/evidence.json). Подробные тесты и оборудование стенда находятся в Stores158. Код проверен на тестовом коммите a4b0e0e, далее добавлена только ведомость.

| Этап | Результат | Тест |
|---|---|---|
| S09 | Поиск, создание, CLID, получение ID 42, одно обновление, отказ старому окну. MVC и V4 в Node | StoreSelectionTests, selection.cjs, RoundTrip |
| S10 | Store и Store.aspx, предзаполнение, автор, даты, отсутствие доступа. Поздний ответ 42 не замещает 43 | StoreCardTests.Read, StoreEditorTests.Navigation |
| S11 | Правила типов, 21 подчёркивание, переходы и изменение только флага или места | Rules, Changed |
| S12 | Стороны и запасной путь, зависимости. Второй договор сохраняет участников 20/21 | Roles, StoreSurfaceTests.Agreement |
| S13 | DS_person, Serializable, контроль снимка, RETURN, проверка чтением, разница связей и откаты. Скрытый отчёт сохранил позицию 9 | StoreWriteTests, StoreAtomicTests.Card, verify_scope.py |
| S14 | Apply → ID 42 → поздняя правка → изменение того же ID. Отмена, draft, возврат, URL экспорта | StoreEditorTests, StoreActionTests |
| S15 | StoreOrder и StoreOrder.aspx, перемещение и исключение, 7+24 исходных массива | StorePlanTests, StoreSurfaceTests.Plan |
| S16 | Два независимых отчёта, 701 строка, откат, отказ при изменении состава, смена A/B | StorePlanSaveTests, StoreAtomicTests.Plan |
| S17 | Карточка на дату, банковские счета, 183, валюты, подпись, однозначная должность | StoreRequisiteTests, verify_scope.py |
| S18 | StorePerson и StorePerson.aspx. Девять флагов, RU/EN, повторная проверка перед открытием. Очистка во время проверки отменила отправку | StoreSurfaceTests.Print, StoreRequisiteTests.Print |

Общие изменения ограничены Entities. Добавлены StoreCard, StoreRules, StoreAgreement, StoreReport, StoreWrite, IStoreWriteAccess, StoreCommitUnknownException, StorePosition, StorePlan, StorePlanData, StoreRequisites, RequisitePerson/Account/Signer и внутренние SQLQueries.Store… для этих сценариев. Существующие публичные сигнатуры, DBSelect, Controls, DALC, Persons, схема и роли не менялись.

### Проверки, первичные ошибки и границы

Одна сборка dotnet build Clayzor.sln -c Release --no-restore -m:2, код 0, 224 предупреждения. dotnet test tests/Clayzor.Lib.Web.Controls.Tests -c Release --no-build. На Stores 4fe0ed7 профиль 354/374, общий без Browser 4038/4058, коды 1. В обоих одни и те же 20 падений. G1 287/287, код 0. Удалён дублирующий маршруты StoreRoutes.razor и вынесен текст команд из значения ячейки в доступные подписи. На a1483771 адресные Release-сборки Stores и тестов завершены успешно. Проверена DLL. Весь профиль Stores 374/374, включая 57 новых случаев, код 0. check.py proof подтвердил все 20 Failed → Passed. Общий набор повторно не запускался. Пропусков нет, наборы пересекаются.

Фильтры профиля и G1 как в #154. Общий FullyQualifiedName!~Browser. UI 1.2 scan 53 файла, затем повтор изменённой области, ошибок 0, 14 сигналов ручной проверки, включая Mud-контролы, фокус, пагинацию и действия во время ожидания. Contract 25, budget расчётный, Node 54/54 и отдельная модель selection.cjs. SQLite verify_scope.py исполняет захваченные запросы с моделью ролей и действующих лиц. Код 0. При разработке исправлены материализация строки отчёта Dapper, неверное снятие места при пустом ответе справочника и повторное завершение регистрации draft после сброса. Первые ошибки подготовки тестов включали отсутствующие зависимости, неверный селектор autofocus и импорт пространства имён. Логи сохранены.

Рабочая копия пакета, исходные TRX, commands.txt и files.csv в C:\ClayzorPackages\Promts\Clayzor_Continue_20261224\Codex\result-158. verify.py проверил 22 этапа, 104 строки, 81 параметр. Таблица аргументов V4 в evidence/S13.md. Реальные типы, длины SP и триггеры D3 не проверены. В рабочем хосте нет подтверждённого поставщика IStoreWriteAccess, поэтому сохранение карточки и порядка отключено. В тестах реальная команда Dapper выполняется на изолированных соединениях. Для D2 до подтверждения запрещены спорные типы и пустая пара 2, у 11/12 договор зависит от несовпадения сторон. Внешние D5/D6, настоящие роли и каталог, конкуренция SQL Server, 1С, SSRS, CSS, фокус, drag, cookies другого домена и S21 не проверялись. Реальных записей и внешних бизнес-вызовов не было.

#156 содержит ST-001 VERIFIED, ST-002 BLOCKED, ST-003 OPEN. Для плана остаются ссылки лиц, для карточки — проверка присутствия по ID. Автопроверка разрешений отклонила отдельную публикацию в #156. Новые ID там не зарегистрированы. На localhost:5026 работает Release a1483771, PID 9584. Следующий шаг — независимое ревью #158.

### Сравнения main
- [Clayzor.Lib.Entities](https://github.com/Postnn/Clayzor.Lib.Entities/compare/ad059ad29d2f5a8faf396387f00a1b91cb39a1d9...58884cc3fa19b3ebaa464d80a61c38e513ac61c2) — ad059ad29d2f5a8faf396387f00a1b91cb39a1d9 → 58884cc3fa19b3ebaa464d80a61c38e513ac61c2
- [Kesco.App.Web.Stores](https://github.com/Postnn/Kesco.App.Web.Stores/compare/0edfe0bd1ff7b93264e2d772e619c947b5ed9c83...a14837719589dc67b63dab63470e0b6ca473ce95) — 0edfe0bd1ff7b93264e2d772e619c947b5ed9c83 → a14837719589dc67b63dab63470e0b6ca473ce95
- [Clayzor.Lib.Web.Controls.Tests](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/compare/53584ca3342098a5c705cc95ba095d74da0e14b6...331c7df55739c82ef9b1aad248c6805628d50edb) — 53584ca3342098a5c705cc95ba095d74da0e14b6 → 331c7df55739c82ef9b1aad248c6805628d50edb

## 24.12.2026 · GOAL 01 · #158 R2 · ST-006–ST-010 FIXED

Старт 18:19 МСК с чистого 6031e7cbb63435fe2f5bd12b73883f3bbd435c5e. По [адресному заданию](https://github.com/Postnn/Clayzor/issues/158#issuecomment-8037616305) исправлены только пять блокеров [реестра](https://github.com/Postnn/Clayzor/issues/156#issuecomment-8037604700). Следующий шаг — независимая перепроверка этих ID. S19 и merge не начинались.

| ID | Пройдено до → после | Наблюдение на изолированном транспорте |
|---|---|---|
| ST-006 | 0/4 → 4/4 | Создание и открытие типов 1/8. Вместо Rejected с пустым label обработчик OpenItemAsync → ApplyAsync вернул Accepted для одного ID 42 с подписью «Счёт #42 (номер неизвестен)». Одно обновление каталога, служебная пара 21 подчёркивания сохранена. |
| ST-007 | 2/6 → 6/6 | На смене ресурса 4 → 1 и 1 → 4 после чужого изменения было ложное добавление или удаление. Теперь нетронутые флажки дают 0 DML участия. Явная правка даёт одну команду, конфликт останавливает транзакцию до SP. Скрытая связь 99 сохранена. |
| ST-008 | 2/5 → 5/5 | Второе окно получило JSON первого. При изменении карточки, только участия или обоих теперь 0 SP и 0 DML, текст черновика остался доступен. При совпадении исходного снимка восстановление и применение прошли с явной правкой участия и без неё. |
| ST-009 | 2/5 → 5/5 | При правке примечания в параметрах процедуры и в контрольном чтении сохранились West у типа 21 и OLD в IBAN типа 1. При переходе 2 → 21 и создании подставленные скрытые значения не перенесены. У существующей записи подмена филиала не заменила исходный West. |
| ST-010 | 0/2 → 2/2 | До исправления при задержанном ACK ввод принимался и изменял карточку. Теперь заблокированы поля и уже доставленное событие. После отказа доступна правка с последующим UPDATE 42. Один INSERT. Отдельный LateInput сохранил позднюю правку при Apply. |

В Entities исправлены StoreCard.Caption (bf26a73) и StoreWrite.SaveAsync с подготовкой аргументов (f50f306). Для того же типа исторические значения берутся из исходной записи, которая сверяется в транзакции. В Stores 4017a12 и 8fa6cee обновлены StoreEditor.razor, StoreEditor.Actions.cs и локальный CSS. Панель переносит только явно изменённые строки с их исходной версией. Черновики без сведений об исходной версии также блокируют запись до явного сброса. При конфликте следует перенести нужный текст перед сбросом. Публичные сигнатуры, Controls, схема, SP, права и чужие модули не менялись.

[Регрессии StoreGoalRepairTests](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/blob/66008c59a31b1e81ba9d78640f943d37424584d5/Stores158/StoreGoalRepairTests.cs) · [Трассы, SHA256, blob и статусы](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/blob/f0e0c475e3fceb8eaeaf52c51e232448c4c4a163/Stores158/repair-evidence.json). После проверенного 66008c5 добавлена только ведомость. Проверены неизменные SHA256 StoreGoalRepairTests.cs и StoreActionTests.cs. Исходный Release a1483771 и Entities 58884cc3 дали 6/22, код 1. Промежуточный Debug 55/57, блокировка события работала, тест поля не видел явный disabled. После уточнения 4/4. Первый Release остановил StyleGuard CLAY002, оформление вынесено из разметки в локальный CSS.

Итоговый dotnet build Clayzor.sln -c Release --no-restore -m:2 — 178 предупреждений, 0 ошибок. dotnet test tests/Clayzor.Lib.Web.Controls.Tests -c Release --no-build, фильтр FullyQualifiedName~ для StoreGoalRepairTests, StoreActionTests, StoreCardTests, StoreEditorTests, StoreAtomicTests, StoreWriteTests, StoreSelectionTests, StoreSurfaceTests.Agreement, ClaySelectAdvancedSearchServiceTests через ИЛИ. 72/72, из них 22 регрессии, 0 пропусков. Оба кода 0. check.py proof дал 16 переходов Failed → Passed. Полный общий набор вне пяти ID не запускался. UI 1.2 scan семи файлов без ошибок, пять сигналов UI04/07 по фокусу и Mud-полям. Проверены состояние ввода, отказ и повторное действие bUnit. Геометрия и физический ввод остаются внешними. Contract 25/25, budget расчётный, Node 54/54. Материалы C:\ClayzorPackages\Promts\Clayzor_Continue_20261224\Codex\result-158-R2.

Неизвестных исходов рабочих операций нет. На модели исключение commit остаётся отдельным неподтверждённым исходом без автоматического повтора. Не использовались реальные БД, браузер, 1С и SSRS. Ограничения #158 по D3 и рабочему IStoreWriteAccess сохранены. На localhost:5026 процесс 17188, Release Stores 8fa6cee и Entities f50f306.

### Сравнения main
- [Clayzor.Lib.Entities](https://github.com/Postnn/Clayzor.Lib.Entities/compare/58884cc3fa19b3ebaa464d80a61c38e513ac61c2...f50f306069e7913d7cf498c179c3cb95a00c7b04) — 58884cc3fa19b3ebaa464d80a61c38e513ac61c2 → f50f306069e7913d7cf498c179c3cb95a00c7b04
- [Kesco.App.Web.Stores](https://github.com/Postnn/Kesco.App.Web.Stores/compare/a14837719589dc67b63dab63470e0b6ca473ce95...8fa6cee5183773b0dd2ce383dd646fd978f5bb3e) — a14837719589dc67b63dab63470e0b6ca473ce95 → 8fa6cee5183773b0dd2ce383dd646fd978f5bb3e
- [Clayzor.Lib.Web.Controls.Tests](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/compare/331c7df55739c82ef9b1aad248c6805628d50edb...f0e0c475e3fceb8eaeaf52c51e232448c4c4a163) — 331c7df55739c82ef9b1aad248c6805628d50edb → f0e0c475e3fceb8eaeaf52c51e232448c4c4a163

## 25.12.2026 · GOAL 02 · #160 · S19/S20 — остановка перед S21

Запуск 1 с 11:14 МСК. База ea17f34edb3187e759eee3bbcdca3f9056bbb897, main, 16 закреплённых модулей. Рабочий маршрут /srv.asmx сохранён на HTTP 501. Только тестовый Kestrel на loopback со случайным портом. S21 и S22 не начинались. Merge и синхронизацию с kimi не выполняли. Ожидать явного сообщения координатора в #160 об окончании второй интеграции с точным SHA и разрешением продолжить. GOAL 02 не завершён.

[Реестр девяти проверок и SQL](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/blob/21398ac6dfbff59eb5473d1be157fe3afa649b5b/Stores160/evidence.json) · [Обмен и diff](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/blob/21398ac6dfbff59eb5473d1be157fe3afa649b5b/Stores160/exchanges.json)

| ID | Статус | Результат |
|---|---|---|
| S19-01 | IMPLEMENTED | Search(777, …) вернул 0, 1, 2 без out id. В модели SQL совпадения ∅, [101], [101,102]. |
| S19-02 | IMPLEMENTED | North и Dock  North дали [101,102], обратный порядок ∅. UI нашёл [103] по филиалу. Пустая кличка допустила 103, отсутствующая строка и NULL не дали 104/105. |
| S19-03 | IMPLEMENTED | Пять фильтров кодов, регистр, пересечение повторных списков, исключения и противоречия проверены после Dapper. Неверные параметры и неподдержанные значения storeactual не дошли до DS_person. |
| S19-04 | BLOCKED | D5 BLOCKED. На 25.12.2026 12:00 старые 1 → [101], 0 → [102,103]. По интервалу активны [101,102], неактивны [103,106], только истекшие [103]. До решения оба значения возвращают Fault. |
| S20-01 | IMPLEMENTED | GetCaption вернул I/Склад <А> & Б, подпись выбора в обратном порядке. Проверены I, N, #46 для SQL NULL и ограничение 100. |
| S20-02 | IMPLEMENTED | GetCaption_Keeper и GetCaption_Keeper1 вернули Банк & Ко и Банк & Ко--Склад <А> & Б. При отсутствии #999. Длинная составная подпись сохранила 211 символов. |
| S20-03 | IMPLEMENTED | GetInfo отдал storeKeeper, storeManager, storeType, storeResource по порядку. Полный набор 7/9/2/183, частичный 7/пусто/2/пусто, четыре пустые строки для отсутствующего. |
| S20-04 | IMPLEMENTED | Два клиента wsdl.exe из WSDL, отражённого по исходному классу V4, успешно разобрали 18 обменов. У 5 операций SOAP 1.1/1.2 семантический diff пуст. Боевой WSDL и клиент не проверены. |
| S20-05 | IMPLEMENTED | По каждой операции и версии проверены анонимный вход, неизвестный сотрудник, сбои DS_user и DS_person. HTTP 500 Fault без деталей и ложного успешного ответа. Нет чтения складов без сотрудника. |

### Контракт и границы

Entities добавляет StoreSoapSearch.FindAsync, StoreSoapRow.ReadAsync и внутренние SQLQueries.StoreSoapSearch, StoreSoapRead. DS_person и представления под текущим сотрудником. Поиск не вызывает Search.aspx. Параметры передаются через Dapper. Повтор списка типов означает пересечение, исключения накапливаются, противоречивые скаляры, пустые значения и неизвестные ключи отклоняются. D5 не решён. В старом условии для 1 одновременно До раньше текущего момента и До минус день позже него. Для обычного конечного срока это невозможно. Обе ветки 0 и 1 на тестовом хосте дают явный SOAP Fault до чтения складов. SQLite проверяет фиксированные данные, для обычных слов моделирует функции Инвентаризации тождественным преобразованием. Реальные UDF, varchar(100), collation, WSDL с сервера и исторический бинарный клиент не проверены.

Stores добавляет SoapCore 1.2.1.18 и IStoreSoapService, StoreSoapService с проверкой HTTP-пользователя и Employee на DS_user при каждом вызове. Существующие API не менялись. Единственный потребитель новых операций в этом составе — изолированный хост в Stores160. Старый srv.asmx.cs взят из ef702c191c66222b38a50a771f2cf22e13d8cb63 (кодировка 1251), SQLQueries.cs из 7049398ee10b8412932b38b2e1a9549197aa2f77. В legacy.ps1 неизменённый класс скомпилирован с недоступными для выполнения зависимостями SQL и отражён ServiceDescriptionReflector. Внешних обращений к V4 не было. Полученный WSDL SHA256 4B099104A3688808A61C2DCE72917E6B340573A5D5D33E662D1CD5DE0314A89E. wsdl.exe из SDK .NET Framework 4.8 сгенерировал отдельные SOAP и SOAP12 прокси. Сравнение учитывает типы, порядок, namespace, wrapper, message, binding, SOAPAction и адрес. Отличия документации, префиксов и отступов не учитываются. Исходные серверные faults не снимались.

### Доказательства запуска

Первая реализация GetInfo передавала правильный XML, но WSDL содержал лишнее GetInfoResult. После добавления строгой проверки Description было 5/6. Использована исходная сигнатура с четырьмя out, теперь 6/6 и пустой семантический diff. Сохранены 120 обезличенных пар. На каждую версию 28 успешных и 23 отрицательных запроса через HttpClient, дополнительно 8 успешных и один Fault через прокси старого контракта. Проверены /srv.asmx и /virtual/srv.asmx, форматы text/xml и application/soap+xml.

dotnet build Clayzor.sln -c Release --no-restore -m:2 — 224 предупреждения, 0 ошибок. dotnet test tests/Clayzor.Lib.Web.Controls.Tests -c Release --no-build с фильтром FullyQualifiedName~StoreSoapSearchTests|FullyQualifiedName~StoreSoapContractTests, задан STORES160_CLIENT. 8/8, пропусков 0. На проверенном коммите 99315e8 после прогона добавлены только evidence.json и exchanges.json. Все коды итоговых проверок 0. Повтор моделей из каталога тестов — python -X utf8 -I Stores160/verify_search.py Stores160/evidence.json, verify_read.py с тем же файлом и verify_wire.py с Stores160/exchanges.json. Результаты совпали с TRX. Общие и UI-наборы принятых этапов не повторялись.

Пакет C:\ClayzorPackages\Promts\Clayzor_Continue_20261224\Codex\result-160 содержит команды, WSDL, TRX, файлы и рабочий Stores_Clayzor_Migration. Обновлены только S19/S20 в Progress.csv, Checks.csv и evidence. verify.py завершён с кодом 0. Сохранены 104 проверки и прежние строки. Приложение Stores на localhost:5026, PID 13324, Release bf3f953, Entities 53de7bd. Тестовые хосты завершены. Рабочих запросов, записей, IIS, 1С и SSRS не было.

### Сравнения main
- [Clayzor.Lib.Entities](https://github.com/Postnn/Clayzor.Lib.Entities/compare/f50f306069e7913d7cf498c179c3cb95a00c7b04...53de7bdfd30c2da14da45266a5e50628d4045acc) — f50f306069e7913d7cf498c179c3cb95a00c7b04 → 53de7bdfd30c2da14da45266a5e50628d4045acc
- [Kesco.App.Web.Stores](https://github.com/Postnn/Kesco.App.Web.Stores/compare/8fa6cee5183773b0dd2ce383dd646fd978f5bb3e...bf3f953fd764318f609b19625c42a31155f8c787) — 8fa6cee5183773b0dd2ce383dd646fd978f5bb3e → bf3f953fd764318f609b19625c42a31155f8c787
- [Clayzor.Lib.Web.Controls.Tests](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/compare/f0e0c475e3fceb8eaeaf52c51e232448c4c4a163...21398ac6dfbff59eb5473d1be157fe3afa649b5b) — f0e0c475e3fceb8eaeaf52c51e232448c4c4a163 → 21398ac6dfbff59eb5473d1be157fe3afa649b5b

## 25.12.2026 · GOAL 02 · #160 · адресная сдача S19-04 по D5

База main 3262795283cd03e59af2ae6ee67b6245390572e1. Только [решение D5](https://github.com/Postnn/Clayzor/issues/160#issuecomment-8061320671) и [контрольные примеры](https://github.com/Postnn/Clayzor/issues/160#issuecomment-8061392045). S19-04 IMPLEMENTED на изолированном транспорте. [Парные HTTP-запросы, SQL, параметры, ID, ответы и хеши](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/blob/0b273dd14df0a3df9fc636d471f3e5930d7a2da6/Stores160/d5-evidence.json)

Entities e2623bc. StoreSoapSearch.Parameters разбирает строго yyyyMMdd через DateOnly, одинаковый повтор допустим. SQLQueries.StoreSoapSearch добавляет фиксированный предикат только при наличии ключа. DbType.Date, параметр @D, обе указанные стороны проверяются через fn_ДействующиеЛица(@D). Текстовый поиск, публичные сигнатуры, Stores bf3f953f, DBSelect, UI, ST-011 и рабочий HTTP 501 не менялись.

| StoreActual | Условие | Ожидались и получены ID | SearchResult |
|---|---|---|---|
| отсутствует | без ограничений даты | 101, 102 | 2 |
| 20251231 | до начала 102 | 101 | 1 |
| 20260101 | начало 102 включительно | 101, 102 | 2 |
| 20261225 | оба лица действуют | 101, 102 | 2 |
| 20261226 | конец 102 исключительно | 101 | 1 |
| 20261225 | не действует распорядитель 10 | 101 | 1 |
| 20261225 | не действует хранитель 7 | ∅ | 0 |

На обеих версиях SOAP 25.12.2026 выполнено по 23 запроса к локальному /virtual/srv.asmx до и после. На исходной Entities 53de7bdf все 20 корректных входов с датой получили HTTP 500 без чтения складов, после исправления HTTP 200 и точные ID и количество. Четыре входа без даты остались успешными. Все 22 недопустимых или несогласованных входа, включая 1/0, невозможную дату и разные даты в повторах, получили Fault до DS_person. Проверены открытые границы 101, отсутствие распорядителя у 107, високосная дата, регистр и сочетание с типами и исключением.

Тестовый коммит 91f58fd. После прогона добавлен только d5-evidence.json. Проверены blob и SHA256 четырёх неизменных файлов стенда. Условие Fault задано явно. Для этих тестов Kestrel передаёт SQL и параметры после Dapper в actual.py. SQLite исполняет SELECT с моделью действующих лиц. Полученные ID формируют ответ транспорта для Search. Текстовые UDF моделируются для простых слов. Реальный SQL Server, UDF и исторический клиент не проверялись.

Исходный Release 0/2, код 1. Debug 4/4. Итоговый dotnet build Clayzor.sln -c Release --no-restore -m:2, 224 предупреждения, 0 ошибок. dotnet test tests/Clayzor.Lib.Web.Controls.Tests -c Release --no-build с фильтром FullyQualifiedName~StoreSoapSearchTests|FullyQualifiedName~StoreSoapContractTests.StoreActual, 4/4, пропусков 0. check.py proof подтвердил два перехода Failed → Passed. Повтор из тестового репозитория python -X utf8 -I Stores160/actual.py Stores160/d5-evidence.json подтвердил 46 случаев. Итоговые коды 0.

C:\ClayzorPackages\Promts\Clayzor_Continue_20261224\Codex\result-160-D5 содержит TRX, команды, хеши и рабочий комплект. Обновлены S19-04, строка S19 и evidence/S19.md, остальные записи сверены. verify.py код 0. Stores на localhost:5026, PID 7076, Release Entities e2623bc. Следующий шаг — адресная проверка S19-04. Остановка до завершения второй интеграции и отдельного разрешения координатора. S21, S22 и merge не начинались.

### Сравнения main
- [Clayzor.Lib.Entities](https://github.com/Postnn/Clayzor.Lib.Entities/compare/53de7bdfd30c2da14da45266a5e50628d4045acc...e2623bc53d30b601a4045b4c2ad1f966494bb9ec) — 53de7bdfd30c2da14da45266a5e50628d4045acc → e2623bc53d30b601a4045b4c2ad1f966494bb9ec
- [Clayzor.Lib.Web.Controls.Tests](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/compare/21398ac6dfbff59eb5473d1be157fe3afa649b5b...0b273dd14df0a3df9fc636d471f3e5930d7a2da6) — 21398ac6dfbff59eb5473d1be157fe3afa649b5b → 0b273dd14df0a3df9fc636d471f3e5930d7a2da6

## 25.12.2026 · GOAL 02 · #160 · S19-04 · окончательная семантика D5

[Решение владельца](https://github.com/Postnn/Clayzor/issues/160#issuecomment-8061495001) отменяет прежний отказ для 1 и 0. [Контрольные примеры](https://github.com/Postnn/Clayzor/issues/160#issuecomment-8061392045). Исходная база ревью 3262795283cd03e59af2ae6ee67b6245390572e1. На момент запуска main уже содержал её прямого потомка ddcb635b с поддержкой явной даты. Эта работа сохранена. Исправление ограничено S19-04. Статус IMPLEMENTED в изолированном контуре.

Entities 0898de03. StoreSoapSearch.FindAsync сохраняет прежнюю сигнатуру и получил перегрузку с TimeProvider. Параметры yyyyMMdd и 1 выбирают действующие склады. 0 отрицает полное условие действия в SQLQueries.StoreSoapSearch, сохраняя проверку остальных фильтров. Срок [От, До), NULL открывает границу. Каждое указанное лицо проверяется на ту же дату. При отсутствии ключа нет @D и проверки действительности. Stores eb00db57 передаёт часы запроса, по умолчанию системные. Публичный SOAP-контракт и рабочий HTTP 501 сохранены. Изменений классификации Fault по ST-011 нет.

| Набор на 25.12.2026 | Без ключа | 1 и явная 20261225 | 0 |
|---|---|---|---|
| Dock, все лица действуют | 101, 102 | 101, 102 | ∅ |
| Dock, не действует распорядитель 10 | 101, 102 | 101 | 102 |
| Dock, не действует хранитель 7 | 101, 102 | ∅ | 101, 102 |
| Dock, только 7/10, ресурс 5, тип 2, не действует 10 | 102 | ∅ | 102 |
| Boundary, ресурс 4, тип 1, кроме 114 | 108, 109, 110, 111 | 108 | 109, 110, 111 |
| Solo, распорядитель не задан | 107 | 107 | ∅ |

Оба протокола дали одинаковые результаты. В каждой строке проверены равенство 1 и явной даты, пустое пересечение 1 и 0 и равенство объединения выдаче без ключа. 108 начинается сегодня, 109 заканчивается сегодня исключительно, 110 будущий, 111 истёкший. Исключены 112–115, не удовлетворяющие ресурсу, тексту, исключению или типу. Для исходного Dock без даты, затем 20251231, 20260101, 20261225 и 20261226 получены 2/1/2/2/1. Проверены открытые границы, 29 февраля, регистр, повторы и контролируемые отказы.

[Сценарии, SOAP, SQL, параметры, ID, ответы до и после](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/blob/fac570f4f60aed69bce168ea0767cbb9dc270bdd/Stores160/d5-final.json). Сохранились хеши всех шести файлов проверок. Для базы 32627952 Entities 53de7bdf собрана из git archive в отдельном каталоге с локальной ссылкой на DALC. Одна тестовая DLL на обеих исходных версиях, 2/2 Failed в каждой. Из 104 запросов на первой базе 60 допустимых запросов получили Fault, после предыдущей сдачи 28. На итоговом составе 76 ожидаемых успехов и 28 ожидаемых Fault до DS_person, 0 ложных отказов. check.py proof подтвердил переходы по обоим протоколам относительно обеих баз.

Тестовый коммит b07b4c9, после прогона добавлен только d5-final.json. Реальный Kestrel /virtual/srv.asmx, фиксированный календарь 25.12.2026, для сокращений ровно одно чтение за запрос. DbType.Date передан в SQL. Модель SQLite исполняет захваченный SELECT с параметрами Dapper, возвращает найденные ID в тестовый транспорт. SearchResult проверен по HTTP. Команда из тестового репозитория python -X utf8 -I Stores160/actual.py Stores160/d5-final.json подтвердила 104 случая. Реальный SQL Server, UDF, рабочие права и исторический клиент не проверены. Прокси из отражённого WSDL пересобраны, не использованы как доказательство запуска реального клиента.

dotnet build Clayzor.sln -c Release --no-restore -m:2, 225 предупреждений и 0 ошибок. dotnet test tests/Clayzor.Lib.Web.Controls.Tests -c Release --no-build с фильтром FullyQualifiedName~StoreSoapSearchTests|FullyQualifiedName~StoreSoapContractTests.StoreActual, 4/4, нет пропусков. Оба кода 0. Рабочий пакет C:\ClayzorPackages\Promts\Clayzor_Continue_20261224\Codex\result-160-D5-final, verify.py код 0. Обновлены строка S19, проверка S19-04 и evidence/S19.md. Остальные строки сохранены.

Stores слушает localhost:5026, PID 6236, версии eb00db57 и 0898de03. Следующий шаг — адресная проверка D5. Остановка перед S21. S21, S22, merge и развёртывание не запускались.

### Сравнения main
- [Clayzor.Lib.Entities](https://github.com/Postnn/Clayzor.Lib.Entities/compare/e2623bc53d30b601a4045b4c2ad1f966494bb9ec...0898de034ec1e69a3b1a92d3dade5d51faf31c66) — e2623bc53d30b601a4045b4c2ad1f966494bb9ec → 0898de034ec1e69a3b1a92d3dade5d51faf31c66
- [Kesco.App.Web.Stores](https://github.com/Postnn/Kesco.App.Web.Stores/compare/bf3f953fd764318f609b19625c42a31155f8c787...eb00db57dea0d32d66991bcac45492ce1c07ebc6) — bf3f953fd764318f609b19625c42a31155f8c787 → eb00db57dea0d32d66991bcac45492ce1c07ebc6
- [Clayzor.Lib.Web.Controls.Tests](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/compare/0b273dd14df0a3df9fc636d471f3e5930d7a2da6...fac570f4f60aed69bce168ea0767cbb9dc270bdd) — 0b273dd14df0a3df9fc636d471f3e5930d7a2da6 → fac570f4f60aed69bce168ea0767cbb9dc270bdd

## 25.12.2026 · #156 · проход 1 · ST-003–ST-005 · FIXED

[Поручение](https://github.com/Postnn/Clayzor/issues/156#issuecomment-8067888295). Старт 16:49 МСК, база main 50f3e7a7d466db8b7a02868a86d2489374d78842, сверены 16 модулей. [Ведомость, трассы, SQL и хеши](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/blob/6c88042e0138b4b22d2322563052183b4d1feea7/Stores156/evidence.json)

| ID | Исходное наблюдение | После исправления |
|---|---|---|
| ST-003 · FIXED | Refresh отдельно 3/3, 2/3, 2/3. Два падения type при четырёх mudPopover.disconnect. В смеси три раза 55/55. | Отдельно три раза 3/3, в смеси три раза 55/55. Все три отдельных type вновь зарегистрировали четыре disconnect. Открытий окна, дополнительных запросов и записей по старым событиям нет. |
| ST-004 · FIXED | 1/5, прошёл только случай без обоих адресатов. В плане не было переходов. | 5/5. Одинаковые подписи открывают разные ID 71 и 72, CLID 15 и 16. Недоступные стороны не получают ссылки. При отзыве прав и смене плана старый переход не срабатывает. Порядок и выделение сохранены. |
| ST-005 · FIXED | 0/1. После подтверждённого создания 42 реестр оставался пуст. | 1/1. До сохранения аренды нет. Для 42 реестр последовательно показал [54], [54,87], [54], затем ∅. Для 43 — [54], после отзыва и reconnect ∅. Для закрытой записи 44 нет панели, данных и аренды. |

### Реализация и права

- ST-003, тесты 25b26d1. Старое сравнение общего числа JS захватывало отложенную очистку всплывающих элементов MudBlazor после снятия сетки. В двух исходных падениях после события ссылки четыре mudPopover.disconnect, после сортировки и страницы ни одного. Refresh фиксирует последовательность и допускает только этот вызов очистки. Отдельно проверены отсутствие clayFormWindow.open, неизменность команд DS_user, один исходный запрос DS_person, ноль записей, снятие выдачи и успешный следующий поиск после восстановления. Без Sleep, повторов до успеха или изменения параллелизма. Тип воспроизведён. Точный состав JS в более ранних сбоях offline/rights установить по общему счётчику нельзя.
- ST-004, Entities 1521261, Stores 7b363fd. В StorePosition добавлены nullable KeeperId и ManagerId без изменения конструктора. SQLQueries.StorePlanRows получает оба ID и клички только из отдельных LEFT JOIN к vwЛица при fn_Лица_УровеньДоступа > 0. Это соответствует порогу PersonAccessPolicy.CanReadDossier для подтверждённого сотрудника. Нет вывода ID из произвольной подписи. При клике проверяются действующий контекст, отчёт и актуальная связь через повторное чтение плана без замещения локального порядка. ClayFormWindowService получает URI_person_form и id, clid, ключ persons-dossier-ID. На смене отчёта @key пересоздаёт grid для нового объекта плана. Проверка актуальности и полного состава в StorePlanData.SaveAsync не менялась.
- ST-005, Stores 1fa683b. AddClayEntityPresence уже был зарегистрирован. Подключены ClayToolbar и ClayPresencePanel внутри ClayEntityForm. Ключ DS_person / store / числовой сохранённый ID не зависит от CLID и адреса. При каждом опросе Employee.GetCurrentAsync на DS_user сверяет текущий principal с владельцем, StoreCard.ReadAsync проверяет видимость записи на DS_person, проверяется поколение. Подтверждён только просмотр, право редактирования не выводится из права чтения. Присутствие не заменяет контроль записи. Процессный реестр не объединяет разные процессы IIS.

### Доказательства и границы

Один dotnet build Clayzor.sln -c Release --no-restore -m:2, код 0, 225 предупреждений, 0 ошибок. dotnet test tests/Clayzor.Lib.Web.Controls.Tests -c Release --no-build. Отдельно 117/117, включая 51 Persons, 7 ClayPresence и потребителей карточки и плана, без пропусков. Фильтры через FullyQualifiedName~ и ИЛИ — StorePlanPartyTests, StorePresenceTests, StorePlanSaveTests, StorePlanTests, StoreAtomicTests, StoreEditorTests, StoreActionTests, StoreSurfaceTests, StoreGoalRepairTests, ClayPresenceTests, PersonAccessGuardTests, PersonAccessPolicyTests, PersonDossierP13Tests, PersonDialogTests. Для ST-003 ровно по три последовательных запуска каждого режима до и после. Отдельный StoreRepairTests.Refresh и смешанный StoreRepairTests, StoreSearchStageTests, Store150RecoveryTests, StoreG1PaginationTests, StoreAdditionalTests. Наборы не суммировать.

До исправления ST-004/005 на DLL исходного состава red3.trx 1/6. С теми же тестами в release.trx 6/6. check.py proof подтвердил пять переходов и отдельно Refresh(type) между вторыми одиночными запусками с уточнённым критерием JS. Первые проблемы стенда — компиляция сравнения массива через await, неполная схема первой строки ScriptedDataReader и ссылка на уже перерисованный элемент. В проверке смены плана следующая команда B сначала не открывала досье из-за старой привязки колонки. После @key сценарий и проверка пустого B прошли. SQLite по фактической команде Dapper подтвердил семь сохранённых строк, порядок, отсутствие закрытых кодов и отзыв доступа. Повтор из тестового репозитория python -X utf8 -I Stores156/verify_parties.py Stores156/evidence.json. UI 1.2 scan 10 файлов, 0 ошибок и 7 сигналов UI04/07, contract 25/25, budget расчётный, Node 54/54. После 48d4bf3 добавлена только ведомость.

C:\ClayzorPackages\Promts\Clayzor_Continue_20261224\Codex\result-156 — TRX, команды и SHA256. Использованы изолированные bUnit, JS-приёмник, тестовые подключения и процессный реестр. Реальная БД, физические окна, геометрия и интеграция Persons не проверялись. Рабочая запись не включалась. Stores на localhost:5026, PID 15600, Release 1fa683b и Entities 1521261. ST-002, ST-011 и VERIFIED без изменений. Следующий шаг — независимая проверка трёх ID. Остановка перед S21. Не выполнялись S21, S22, merge, синхронизация и развёртывание.

### Сравнения main
- [Clayzor.Lib.Entities](https://github.com/Postnn/Clayzor.Lib.Entities/compare/0898de034ec1e69a3b1a92d3dade5d51faf31c66...15212612371ea464027bdd8fd7042f445664fa9b) — 0898de034ec1e69a3b1a92d3dade5d51faf31c66 → 15212612371ea464027bdd8fd7042f445664fa9b
- [Kesco.App.Web.Stores](https://github.com/Postnn/Kesco.App.Web.Stores/compare/eb00db57dea0d32d66991bcac45492ce1c07ebc6...1fa683b457e6c1c11064145da409ce74f7e1401a) — eb00db57dea0d32d66991bcac45492ce1c07ebc6 → 1fa683b457e6c1c11064145da409ce74f7e1401a
- [Clayzor.Lib.Web.Controls.Tests](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/compare/fac570f4f60aed69bce168ea0767cbb9dc270bdd...6c88042e0138b4b22d2322563052183b4d1feea7) — fac570f4f60aed69bce168ea0767cbb9dc270bdd → 6c88042e0138b4b22d2322563052183b4d1feea7

## 26.12.2026 · #161 · UI-01–04 · остановка перед S21

База 7b57d5bd28252231cc5598001904bdcfb38bbab5. Работа с 15:21 МСК. Все четыре компоновки IMPLEMENTED. [Галерея 27 пар PNG](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/blob/59bd22d03c4dcb72f278759cbbe439e73ec1f1d7/Stores161/comparison/README.md) · [Измерения 228 пар, SHA256 и результаты тестов](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/blob/59bd22d03c4dcb72f278759cbbe439e73ec1f1d7/Stores161/comparison/measurements.json)

### Источники и пределы проверки

| Форма | Основание V4, ревизия ef702c19 | Наблюдения на синтетических данных Clayzor |
|---|---|---|
| UI-01 | [Store.aspx](https://github.com/KescoDev/Kesco.App.Web.V4.Stores/blob/ef702c191c66222b38a50a771f2cf22e13d8cb63/Stores/Store.aspx#L26-L151), [справка](https://github.com/KescoDev/Kesco.App.Web.V4.Stores/blob/ef702c191c66222b38a50a771f2cf22e13d8cb63/Stores/hlp/store.htm) | Вместо двух растянутых колонок одна последовательность. Наверху доступные отчёты, потом период и тип. В окне 1366 подписи шириной 140 px, поле названия 400 px. Общая левая граница полей x=171. Филиал и примечание многострочные. |
| UI-02 | [Search.aspx](https://github.com/KescoDev/Kesco.App.Web.V4.Stores/blob/ef702c191c66222b38a50a771f2cf22e13d8cb63/Stores/Search.aspx#L25-L209), [справка](https://github.com/KescoDev/Kesco.App.Web.V4.Stores/blob/ef702c191c66222b38a50a771f2cf22e13d8cb63/Stores/hlp/store_search.htm) | Строка поиска одна. Подпись с флажком, режим и значение сгруппированы, дополнительные запросы последние. При 1366 значение занимает до 220 px. На Full HD обычной плотности панель показывает все 15 условий без внутренней прокрутки. |
| UI-03 | [StoreOrder.aspx](https://github.com/KescoDev/Kesco.App.Web.V4.Stores/blob/ef702c191c66222b38a50a771f2cf22e13d8cb63/Stores/StoreOrder.aspx#L16-L38), [справка](https://github.com/KescoDev/Kesco.App.Web.V4.Stores/blob/ef702c191c66222b38a50a771f2cf22e13d8cb63/Stores/hlp/store_order.htm) | Выбор отчёта, выделение и перемещения собраны над таблицей. Цель и вставка объединены. Без выделения групповые команды видны и отключены. Enter при цели 0 дал первые строки 2 и 4. |
| UI-04 | [StorePerson.aspx](https://github.com/KescoDev/Kesco.App.Web.V4.Stores/blob/ef702c191c66222b38a50a771f2cf22e13d8cb63/Stores/StorePerson.aspx#L36-L154), [обработчики](https://github.com/KescoDev/Kesco.App.Web.V4.Stores/blob/ef702c191c66222b38a50a771f2cf22e13d8cb63/Stores/StorePerson.aspx.cs#L285-L329) | Заголовок с именем, явный выбор русского или английского, отдельная группа из девяти строк. Валюта, счёт и банковское превью в своей строке. Недоступные варианты остаются отключёнными. |

Дополнительно сверены [CSS V4](https://github.com/KescoDev/Kesco.App.Web.V4.Stores/blob/ef702c191c66222b38a50a771f2cf22e13d8cb63/Stores/Kesco.Stores.css), обработчики, JS и [ресурсы RU](https://github.com/KescoDev/Kesco.Lib.Localization/blob/6249acedf9c8b0dcb6cc0387c27afbd37eee8317/ResContainer.ru.resx). Два субагента только читали исходники и проверяли diff. В доступной справке и пакетах нет подлинных снимков V4. По [уточнению](https://github.com/Postnn/Clayzor/issues/161#issuecomment-8092878330) визуальный паритет V4 BLOCKED для всех четырёх форм. Нужны сопоставимые состояния карточки новой, склада, банковских типов, отказа, поиска с условиями и без, выбора, пустой выдачи, плана с выделением и подтверждением, печати на обоих языках, трёх видов счетов, отсутствия счетов и подписи. Скриншоты показывают эффект изменений Clayzor, эталонная структура восстановлена по коду.

### Измерения

Chrome 159.0.8154.113 headless, Windows, масштаб 100%, 36 одинаковых синтетических строк. Высота строки и видимая область считались по DOM, только полностью видимые по вертикали строки. Основные формы Classic Light/Dark при трёх плотностях и ширине 1920, 1366, 650, 360. Дополнительно 651, 480, 320 в Classic Light обычной плотности. Числа для Light ниже.

| Окно и плотность | Поиск свёрнут | Поиск раскрыт | План |
|---|---|---|---|
| 1920×1080 обычная | 21 → 22 | 13 → 14 | 19 → 20 |
| 1920×1080 компактная | 29 → 30 | 19 → 22 | 27 → 27 |
| 1920×1080 суперкомпактная | 29 → 30 | 20 → 23 | 27 → 27 |
| 1366×768 обычная | 6 → 10 | 2 → 4 | 10 → 12 |
| 651×800 обычная | 6 → 10 | 1 → 4 | 5 → 5 |
| 650×800 обычная | 6 → 10 | 1 → 5 | 5 → 5 |
| 360×800 обычная | 1 → 1 | 0 → 0 | 1 → 1 |

На 1366 панель всех фильтров имеет 274 px видимой высоты и 352 px содержимого, поэтому вертикальный скролл нужен. При 1920 обе высоты 272 px. Переполнение замеренных панелей инструментов по горизонтали сократилось с 25 случаев до 0. На 320–480 при обычной плотности раскрытый поиск требует прокрутки даже для первой полной карточной строки ClayGrid. Прокрутка внутри таблицы и ограничения общего компонента сохранены. Автофокус подтверждён в карточке и поиске. Tab перешёл от названия к хранителю. Превью и подпись проверены на синтетике, код валюты в карточке показан тестовым общим ресурсом. Нет подлинной рабочей БД и печати. Для выбора сохранён один результат. multiReturn проверен как параметр MVC в Node, отдельное групповое возвращение отсутствует в контракте.

### Проверки и публикация

Release решения на Stores 935f66ee и тестах 0c51c23 — 179 предупреждений и 0 ошибок. Фильтр FullyQualifiedName~Tests.Store&FullyQualifiedName!~Browser&FullyQualifiedName!~StoreSoap дал 409/409. Общий FullyQualifiedName!~Browser — 4103 прошли, ошибок 0, пропущен StoreSoapContractTests.Framework без клиента. Новые проверки компоновки 0/8 на базе и 8/8 после, check.py proof для всех. Первичные ошибки старых тестов из-за первого поля и textarea исправлены адресацией по назначению, ожидания поведения сохранены. UI 1.2 scan 33 файла, 0 ошибок, 19 сигналов ручной проверки, contract 25/25, budget расчётный, Node 54/54, selection.cjs код 0.

Отдельно после первого прогона Chrome обнаружил перехват Enter в плане. Через штатный data-clay-enter-native исправлена только группа вставки. На ee22217d и тестах 9da869b адресные Release-сборки и 27/27 проверок успешны, один дополнительный Failed → Passed. Общий набор повторно не запускался. Пересняты план и дополнительные состояния. На 59bd22d добавлены измерения, PNG и уточнение сценария захвата для проверки сброса. Все сравнения, команды и TRX находятся в C:\ClayzorPackages\Promts\Clayzor_Continue_20261224\Codex\result-161. Интерактивный хост работал только на loopback с ScriptedConnection, отдельными настройками в памяти, отключённой записью и черновиками. Отказ, ACK, черновик, сохранение, права, присутствие и переходы проверялись отдельно в тестах компонентов. Не заявляется сквозная приёмка рабочего стенда.

На localhost:5026 процесс 13556, Release ee22217d. Тестовые хосты завершены. Общие сборки, права, SQL, маршруты и бизнес-правила не менялись. Далее адресная проверка четырёх форм. S21, S22, merge и развёртывание не запускались.

### Сравнения main
- [Kesco.App.Web.Stores](https://github.com/Postnn/Kesco.App.Web.Stores/compare/1fa683b457e6c1c11064145da409ce74f7e1401a...ee22217d30eb30fe9283896e04993b05bbe5ebd9) — 1fa683b457e6c1c11064145da409ce74f7e1401a → ee22217d30eb30fe9283896e04993b05bbe5ebd9
- [Clayzor.Lib.Web.Controls.Tests](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/compare/6c88042e0138b4b22d2322563052183b4d1feea7...59bd22d03c4dcb72f278759cbbe439e73ec1f1d7) — 6c88042e0138b4b22d2322563052183b4d1feea7 → 59bd22d03c4dcb72f278759cbbe439e73ec1f1d7

## 26.12.2026 · #161 · итог после снимков владельца · остановка перед S21

Эта запись заменяет промежуточные оценки внешнего вида и метрики предыдущей записи #161. База задания 7b57d5bd. Сохранён промежуточный a504e00c. [Галерея 33 пар PNG](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/blob/afecdf34b841e63839879c5eccd6125311147d26/Stores161/comparison/README.md) · [Измерения 244 пар, SHA256 и результаты тестов](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/blob/afecdf34b841e63839879c5eccd6125311147d26/Stores161/comparison/measurements.json)

| Форма | Эталон | Что сверено |
|---|---|---|
| UI-01 | Два снимка владельца, [Store.aspx](https://github.com/KescoDev/Kesco.App.Web.V4.Stores/blob/ef702c191c66222b38a50a771f2cf22e13d8cb63/Stores/Store.aspx#L26-L151), [справка](https://github.com/KescoDev/Kesco.App.Web.V4.Stores/blob/ef702c191c66222b38a50a771f2cf22e13d8cb63/Stores/hlp/store.htm) | Склад без группы начинаетcя с периода. У транзитного счёта над ним «Выписка по счетам», ниже типа номер, флаг неизвестности, банк, распорядитель, валюта, многострочные филиал и примечание. На 1366 подпись 140 px, название 400 px, поля начинаются на x=171. Сохранены флажки отчётов Clayzor и переход к плану. |
| UI-02 | Два снимка V4 владельца и два уточнения Clayzor, [Search.aspx](https://github.com/KescoDev/Kesco.App.Web.V4.Stores/blob/ef702c191c66222b38a50a771f2cf22e13d8cb63/Stores/Search.aspx#L25-L209), [справка](https://github.com/KescoDev/Kesco.App.Web.V4.Stores/blob/ef702c191c66222b38a50a771f2cf22e13d8cb63/Stores/hlp/store_search.htm) | Профиль из семи условий даёт 3+3+1. Подпись слева, режим над значением, флажок справа. Общая строка одна. Отдельная строка размера страницы и вводный абзац удалены. Видимая надпись «Искать» снята. Оставлены лупа, поле и Enter. Размер 35 сохраняется в гриде. |
| UI-03 | Снимок владельца без выделения, [StoreOrder.aspx](https://github.com/KescoDev/Kesco.App.Web.V4.Stores/blob/ef702c191c66222b38a50a771f2cf22e13d8cb63/Stores/StoreOrder.aspx#L16-L38), [справка](https://github.com/KescoDev/Kesco.App.Web.V4.Stores/blob/ef702c191c66222b38a50a771f2cf22e13d8cb63/Stores/hlp/store_order.htm) | Сверху ОК, Сохранить, Отмена, Закрыть. Девять раздельных столбцов в порядке образца. Без выделения нет панели перемещений. С выделением поле и вставка рядом. В Chrome Enter переместил 2 и 4 в начало, затем отмена восстановила 1. |
| UI-04 | [StorePerson.aspx](https://github.com/KescoDev/Kesco.App.Web.V4.Stores/blob/ef702c191c66222b38a50a771f2cf22e13d8cb63/Stores/StorePerson.aspx#L36-L154) и [обработчики](https://github.com/KescoDev/Kesco.App.Web.V4.Stores/blob/ef702c191c66222b38a50a771f2cf22e13d8cb63/Stores/StorePerson.aspx.cs#L285-L329) | Две версии Clayzor проверены в Chrome. Видны текущий язык, девять опций и вложенные реквизиты выбранного вида счёта. Недоступные строки отключены. Прямое визуальное сравнение RU/EN, отсутствия счетов, трёх видов и подписанта с V4 BLOCKED без снимков этой формы. |

Эталоны владельца просмотрены в чате, не публикуются из-за данных. Сравнение расположения в показанных состояниях, без заявления попиксельного совпадения. Неизвестны масштаб V4 и точный viewport старых снимков. Не показаны в V4 создание, другие банковские типы, отказы, ожидание ACK, настройка, пустая выдача, длинное выделение и подтверждение исключения. Для этих состояний нет прямого визуального эталона. В Clayzor сохранены общий поиск, иконки и пагинация ClayGrid, общие темы, уведомления и штатные действия. Запись и вызовы внешних систем в визуальном хосте отключены.

Полностью видимые строки из 36 в Chrome при 100%, одинаковых входах и плотности. Снимки 1fa683b4 сняты до изменений. Дополнительно для состояний по снимкам владельца эта версия собрана из git archive в изоляции. Результаты для новых состояний взяты на 8e9c70f и после уточнения поиска на 2d1c1af. 242 пары относительно исходной версии и две для последней правки размера 35 относительно 8e9c70f.

| Окно и плотность | Поиск свёрнут | Поиск раскрыт | План с выделением |
|---|---|---|---|
| 1920×1080 обычная | 21 → 22 | 13 → 13 | 19 → 20 |
| 1920×1080 компактная | 29 → 30 | 19 → 21 | 27 → 27 |
| 1920×1080 суперкомпактная | 29 → 30 | 20 → 22 | 27 → 27 |
| 1366×768 обычная | 6 → 10 | 2 → 4 | 10 → 12 |
| 651×800 обычная | 6 → 8 | 1 → 1 | 5 → 8 |
| 650×800 обычная | 6 → 9 | 1 → 4 | 5 → 8 |
| 360×800 обычная | 1 → 1 | 0 → 0 | 1 → 0 |

Панели команд перестали переполняться по горизонтали в 26 замерах. На 1366 остаётся локальная прокрутка полного набора фильтров. В узком окне вёрстка таблицы карточками требует прокрутки, девять отдельных колонок плана увеличили высоту строки. У 360 при обычной плотности полный план с выделением теперь не показывает целую строку без прокрутки. Глобальные стили и компоненты не менялись.

На 8e9c70f решение Release, 177 предупреждений, 0 ошибок. Stores 411/411. Общий набор без Browser 4105 успешно, один пропуск StoreSoapContractTests.Framework, 0 падений. Для 10 проверок компоновки одна DLL на исходной и новой версиях дала 0/10 → 10/10. После удаления лишних текстов и уплотнения строки описания адресные Release-сборки и Stores 413/413. Два теста размера 35 дали Failed → Passed. Общий набор после последних правок поиска повторно не запускался. Новый scan 33 файла, 0 ошибок, 22 сигнала для проверки. Contract 25, Node 54, budget расчётный. Подробности и TRX в C:\ClayzorPackages\Promts\Clayzor_Continue_20261224\Codex\result-161\updated. После 6b88e28 тестового модуля обновлены только файлы сравнения. Все тестовые хосты завершены. На localhost:5026 процесс 1732 из Release 2d1c1af. Далее только проверка четырёх форм. S21, S22, merge и развёртывание не запускались.

### Сравнения с промежуточным составом
- [Kesco.App.Web.Stores](https://github.com/Postnn/Kesco.App.Web.Stores/compare/ee22217d30eb30fe9283896e04993b05bbe5ebd9...2d1c1af160e3277056c0d51ed7a8929402689c05) — ee22217d30eb30fe9283896e04993b05bbe5ebd9 → 2d1c1af160e3277056c0d51ed7a8929402689c05
- [Clayzor.Lib.Web.Controls.Tests](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/compare/59bd22d03c4dcb72f278759cbbe439e73ec1f1d7...afecdf34b841e63839879c5eccd6125311147d26) — 59bd22d03c4dcb72f278759cbbe439e73ec1f1d7 → afecdf34b841e63839879c5eccd6125311147d26

## 27.12.2026 · GOAL 02 · #160 · S21, UI-03, S22 и проход 2

Работа от main 3832ba0efe106e13efd7ec8d968b6e674f6f016f по [решению координации](https://github.com/Postnn/Clayzor/issues/160#issuecomment-8103103387). Доступный локальный объём выполнен. Остановка для независимой приёмки. Не переключать маршруты и не включать запись плана. Предыдущая остановка перед S21 заменена данным решением.

- [Stores 1e250cfe → dc0d5e10](https://github.com/Postnn/Kesco.App.Web.Stores/compare/1e250cfe...dc0d5e10) — StoreOrder, StoreEditor и Actions, Search, Grid, Groups, Selection, StoreCardInput, StorePrint, StoreSearchEditor и StoreSoapService. Номера исходных строк, смена плана, сохранность позднего ввода и восстановление после commit. Сверка подписи, адреса экспорта и ограничений вложенного выбора. Классификация Fault для выделенного хоста, рабочий HTTP 501 сохранён.
- [Entities f3ccc3a2 → 3e342d86](https://github.com/Postnn/Clayzor.Lib.Entities/compare/f3ccc3a2...3e342d86) — StoreDirectoryRow и SQLQueries. Предел параметров, подписи и получение ID групп. Публичные сигнатуры прежних операций сохранены.
- [Controls.Tests 686c7901 → bab2e56d](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/compare/686c7901...bab2e56d) — Stores160/StoreDossierTests, StorePlanNumberTests, StoreSecondPassTests, StoreSoapHost и StoreSoapContractTests.
- [Реестр](../Stores160/Checks.csv) и [этапы](../Stores160/Progress.csv). S19–20 приняты 9/9. [S21](../Stores160/S21.md) охватывает обе стороны редактора и приёмник печати. [UI-03](https://github.com/Postnn/Clayzor/issues/161#issuecomment-8103300412) исправлен. [S22, D1–D6, ревью и возврат маршрутов](../Stores160/S22.md). 104 строки, 4 PASS, 95 IMPLEMENTED, 5 BLOCKED, нет TODO или RUNNING. [Проход 2](https://github.com/Postnn/Clayzor/issues/156#issuecomment-8103340213), ST-011–022 и [дополнения](https://github.com/Postnn/Clayzor/issues/156#issuecomment-8103592453). ST-012 уже устранён в базе в пределах компонентной проверки.
- [Команды и ограничения](../Stores160/S22.md), [результаты](../Stores160/results.json) и [SHA](../Stores160/revisions.json). Сборка Release в bin/Goal27/net10.0, 183 предупреждения, ошибок 0. Stores 460/460. Общий без Browser 4315/4317, после двух нестабильных тестов Persons и Inventory адресно 6/6 с исходными и итоговыми DLL, повтор 4317/4317. 22 Failed → Passed. Node 54/54, selection.cjs и verify.py успешны. Встроенный профиль UI 1.2 имеет два устаревших ожидания отдельной строки поиска, актуальный дополнительный профиль 27/27. Физические окна и геометрия BLOCKED.
- Не менялись Persons, Users, общие ClayGrid/ClayTree, DBSelect, автозагрузка, рабочие подключения, схема, роли, процедуры и IIS. Снимки опубликованного kimi прочитаны отдельно. Общая сборка веток не выполнялась. Пользовательский Stores PID 13552 на 5026 оставлен на исходной версии. Тестовые хосты завершены. Два неотслеживаемых файла ревью ET-01–23 сохранены. Временный пакет с TRX в %TEMP%/StoresFinal27.
- Следующий шаг — независимая проверка по #148/#153 и [подтверждение интеграции Persons](https://github.com/Postnn/Clayzor/issues/160#issuecomment-8103266670). ST-002, S02-01, S08-04, S21-03, S22-02 и S22-03 остаются внешними. До выпуска проверить администрируемые настройки, адреса и доверие, реальные права и контракты SP, Query, печати, 1С, SOAP, браузер и восстановление соединения. Реальных записей, переключений или незавершённых бизнес-операций в этом запуске нет.

## 27.12.2026 · GOAL Stores · после третьей интеграции · #160

[Старт](https://github.com/Postnn/Clayzor/issues/160#issuecomment-8124660733) из c46140bf7cc3f969bf0fd11982908cdb9e6fce65. 17/17 HEAD main и 16/16 gitlink совпадали с опубликованной базой. Ветка kimi не загружалась. Изменения только в двух модулях и материалах Stores. Независимая приёмка по #153 остаётся у #148.

| Модуль и сравнение | Удалённый SHA main |
|---|---|
| [Stores dc0d5e10 → 52652f03](https://github.com/Postnn/Kesco.App.Web.Stores/compare/dc0d5e10cf2e2f7d8bde530d53168858870ccebe...52652f03273044fb4268287e3dd2f50447b4105a) | `52652f03273044fb4268287e3dd2f50447b4105a` |
| [Controls.Tests 8b2416e7 → d98c591a](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/compare/8b2416e7d2267ba677e347ce4f0ba9d6b67162a3...d98c591a557af9e5a4f1b0c81ee8de4ea2adc6d9) | `d98c591a557af9e5a4f1b0c81ee8de4ea2adc6d9` |

- S21-03 IMPLEMENTED. В Persons 870007c1 меню уже реализовано. [Связанный тест](../Stores160/S21.md) передаёт URL из PersonDossierSections через Router в StorePerson.aspx. Проверены один personId=7, повтор, отказ доступа и проекта, настройки и раздельные маршруты. Дефект инициатора для #162 не воспроизведён.
- S08-04 IMPLEMENTED. StoreSettingsAfterMergeTests проверяет применение и отмену видимости колонки и отмену правки составного условия с проверкой следующего SQL. Настройки ClayGrid не менялись.
- S22-03 BLOCKED для реального reconnect. В StoreEditor.razor и StoreEditor.Actions.cs исправлены привязка регистрации к DOM, пропуск первого ввода и перенос запоздалой ошибки регистрации или сохранения на следующую карточку. В StoreDraftIsolationTests и StoreDraftBoundary.test.mjs проверены пользователи 54/87, переключение 42 → 43 → 42, конфликт Web Locks в модели дубликата вкладки. Шесть воспроизведённых падений прошли после исправления с неизменённой сборкой тестов. Рабочая настройка черновиков сохранена.
- [Матрица](../Stores160/Checks.csv) и [этапы](../Stores160/Progress.csv). 4 PASS, 97 IMPLEMENTED, 3 BLOCKED, нет незаполненных критериев. [S22](../Stores160/S22.md) и [протокол](../Stores160/after-merge.json). Release 0 ошибок, 216 предупреждений, адресно 84/84, Stores 478/478. Node 54/54 и оба сценария Stores успешны. UI 1.2 scan без ошибок. Штатный контракт имеет два старых расхождения по отдельному поиску, существующий grid.json 27/27. Эталоны не правились.
- Пользовательский Stores PID 13552 не останавливался и не обновлялся. Тестовые хосты завершены. Рабочие приложения, браузер, БД, IIS и развёртывание не запускались. Не выполнялись merge, изменения общих библиотек, Persons или Users. Два неотслеживаемых файла ревью ET остались вне коммитов. Результаты запусков в %TEMP%/StoresAfter3. Незавершённых записей нет.
- Следующий шаг — независимая проверка по #148, затем только после разрешения координации пройти [Windows.md](../Stores160/Windows.md) с [синтетическими данными](../Stores160/stand-data.json) по S02-01, ST-002, S22-02 и S22-03. Отдельно установить ожидаемый контракт для локальных подборов без внешнего окна. ST-011–022 и UI-03 R2 остаются на прежней независимой приёмке. Выпуск не разрешён.

## 28.12.2026 · Stores · браузерная проверка #165

Цель — функциональная и визуальная проверка после четвёртой интеграции от df1e9620ff111a1594cf35ad32fe68963c7d4405. [Отчёт, реестр и дальнейшая проверка](../Stores160/Browser-04.md) · [галерея](../Stores160/Browser-04/Gallery.md) · [контрольные суммы](../Stores160/Browser-04/PNG.csv). Код продукта и эталоны не менялись. [Оснастка](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/compare/5dc292dfa8d71cc7dbcb435698bdbd4e2549d806...5aa8d367de9ee2fb5d86d86799afb51f3b4b2338) — Stores160/StoreBrowser04Tests.cs и browser04.cjs. Stores 52652f03, Persons 0d2951af. На синтетических адаптерах проверены настоящие формы через Chrome CDP, 288 основных состояний, 67 дополнительных снимков. Адресно 84/84, сборка Release тестового модуля 0 ошибок, 216 предупреждений.

Для следующего прохода открыты ST-023–031. В первую очередь — фоновый ввод под модальным диалогом, сброс незавершённой даты при быстром обновлении, потеря сторон после ручного ввода и Escape, недоступность команд фильтра на узком экране. Остаток BLOCKED — живой V4, реальная конфигурация Windows и два SID, внешние адреса подбора ST-002 и реальные получатели. Предыдущий реестр и статус независимой приёмки ST-011–022 и UI-03 R2 не менялись.

Тестовые хосты и профили Chrome закрыты. Сохранены Users 5022 PID 15216, Persons 5024 PID 18196, Stores 5026 PID 13552 и оба файла ET. Без рабочих подключений, отправок, IIS, merge и исправлений. Дальше — решение владельца по отдельному списку и независимая проверка по #153. Не запускать исправления по этой записи.

## 28.12.2026 · GOAL #167 · исправления ST-023–031

База b64b14ed. Перед #167 опубликовано отдельное исправление 41bf2f23 для единого отступа и подстановки автора. [Статус по ID, условия и ограничения](../Stores160/Repair-167/README.md) · [трассы](../Stores160/Repair-167/runs.json) · [снимки](../Stores160/Repair-167/PNG.csv).

| Модуль и сравнение от базы #167 | Удалённый SHA main |
|---|---|
| [Controls](https://github.com/Postnn/Clayzor.Lib.Web.Controls/compare/546096b0cfac1ce6ea2be316ffbd5161fb3f40e0...56c8f4f2761cc90b064fc6725ac47945cb7878b2) | `56c8f4f2761cc90b064fc6725ac47945cb7878b2` |
| [Stores](https://github.com/Postnn/Kesco.App.Web.Stores/compare/52652f03273044fb4268287e3dd2f50447b4105a...a0d1fe65929b756cfb3d20bceab8e395eb06e244) | `a0d1fe65929b756cfb3d20bceab8e395eb06e244` |
| [Controls.Tests](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/compare/5aa8d367de9ee2fb5d86d86799afb51f3b4b2338...87d4c7a22cbf32ee1bcd2ac1c0f7e1a46a85900f) | `87d4c7a22cbf32ee1bcd2ac1c0f7e1a46a85900f` |

- Controls. ClayEditorToolbar, ClayEditorCancelDialog, ClayFilterDialog, clayEditorFocus.js и clay.css. Защита фона и возврат фокуса, крестик и Escape, ограничение размеров, положение при resize, контраст флажков.
- Stores. StoreEditor, StoreEditor.Actions, StoreField, StoreOrder, Search, Search.Selection и stores-window.js. Не теряется непринятый ввод перед обновлением и выбором, разделены ввод и подтверждение, план фокусирует цель, каталог возвращает фокус инициатору.
- Controls.Tests, только Stores160. StoreBrowser04Tests.cs, Store167Tests.cs, browser04.cjs и verify167.cjs. Release 0 ошибок, 217 предупреждений. 693/693 .NET, 54/54 Node и обе проверки JS Stores, 72 браузерных сценария. Девять ID FIXED для передачи #148 по #153. Отдельно передана особенность aria-disabled. Два старых расхождения профиля UI сохранены, grid.json 27/27.
- Никаких рабочих записей, переключений маршрутов, merge и развёртывания. Собственные процессы закрыты, пользовательские 5022, 5024 и 5026 сохранены. Два файла ET вне индекса. Тестовые материалы в %TEMP%/ClayFields28. Незавершённых операций записи нет. Следующий шаг — адресная независимая приёмка по #167. ST-002 и реальные интеграции остаются открытыми отдельно.
