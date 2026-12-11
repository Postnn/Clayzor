# Inventory F07 — неизменяемые имя и тип услуги SIM

Основание — BETA/Inventory_F07_SIM_Service_Fix.md. Стартовый GitHub main 3d1c31d77675ee3dcd1f731d801f817c081f6973, Inventory 64561d143698859bb049bc3d03f68800bd12ee41, Entities d3f4af167c52e16cabb5e04a352492762f3e9b9f, Tests 70e252cf74e6eb5eaefe74f0490b527f25d4fdd7. Своя копия C:/CLAYZOR-KIMI/Clayzor-inventory-iis-dd86ce4. Локальные правки выбора периода в другой рабочей копии не включены.

## Этапы и контракт

1. Воспроизвести на серверной границе и проверить типы столбцов только чтением.
2. Исправить оба пути записи, проверить сохранённые значения и конкуренцию.
3. Прогнать профиль, сборку и небраузерные тесты, отдельно обозначить границу SQL-фикстуры.

До исправления новый профиль F07: 4 из 8 тестов падали, по два на путь с транзакцией редактора и на прежний путь. В обеих командах имя и тип модели участвовали в проверке периода и в SET; при пустой идентичности отказ происходил до SQL. После правки обе команды под блокировкой читают имя и тип исходной версии по ID и телефону, затем сравнивают пересечения с сохранённой идентичностью. Для сравнения пустой код и NULL равны, при сохранении вид кода не нормализуется. В UPDATE нет изменения имени или типа. Сохранённые значения считываются в локальные SQL-переменные, чтобы их длина не зависела от входных параметров клиента. Оба пути выполняют проверку прочитанной после UPDATE идентичности; транзакционный путь также проверяет редактируемые поля. Если исходная строка не найдена или устарела, проверка версии происходит до проверки пересечений. При создании используются введённое имя или справочный выбор. Валидация дат, версия, принадлежность SIM и проверки прав не ослаблены; в редактировании сервис не требует повторно передавать имя или тип. Диалог ReadOnly не менялся.

Метаданные действующего представления: код varchar(50), имя nvarchar(100), оба поля NOT NULL; в данном SQL-сеансе видна одна строка, пустого кода нет. Обработка исторического NULL/пустой строки отдельно покрыта синтетическими строками. См. TestResults/f07-identity-metadata.json.

## Проверки

- Перед правкой: dotnet test tests/Clayzor.Lib.Web.Controls.Tests/Clayzor.Lib.Web.Controls.Tests.csproj --filter FullyQualifiedName~EquipmentSimServiceIdentityWriteTests --logger "console;verbosity=normal". TestResults/f07-identity-before.log: 4 пройдено, 4 падения.
- Профиль после правки: dotnet test tests/Clayzor.Lib.Web.Controls.Tests/Clayzor.Lib.Web.Controls.Tests.csproj --no-restore --filter "FullyQualifiedName~EquipmentSimServiceIdentityWriteTests|FullyQualifiedName~EquipmentSimServiceNtfTests|FullyQualifiedName~EquipmentSimConcurrencyTests|FullyQualifiedName~Eq9CalendarServiceTests|FullyQualifiedName~Eq8ChildTypeGuardsTests|FullyQualifiedName~EquipmentFormComputerSimServiceCancelTests". TestResults/f07-identity-profile.log: 52/52. Из сервиса прошли оба командных пути, SQL разобран TSql100Parser для SQL Server 2008 R2. Проверены конфликт версии, отказ по привязке и пересечению без commit.
- SQL Server, изолированная фикстура: pwsh -File TestResults/Invoke-F07-IsolatedFixture.ps1 из рабочей копии. Команды загружены из собранной DLL; только два имени представлений заменены на локальные табличные переменные, сняты подсказки блокировки, неприменимые к изолированному тесту. Перед вызовом проверено, что все цели DML — переменные и в команде нет операций DDL. Проверки синтаксиса и размещения блокировок отдельно выполнены на неизменённом тексте. 16/16: пустой и NULL код, пересечение между ними, справочная и новая произвольная услуги, устаревшая версия, другая привязка и сохранение исходной идентичности при входных параметрах длиной 1. TestResults/f07-identity-isolated-sql.json. Реальные представления, триггеры и конкуренция двух Windows-сеансов не исполнялись и не засчитаны; в таблицы БД записи не выполнялись.
- Исходная строка фикстуры №17: «Архивная», тип пустой, стоимость подключения 10. Модель: тот же ID, «Другое», тип _OTHER, стоимость 20. После чтения фикстуры из обоих путей: №17, «Архивная», тип пустой, стоимость 20. С исходным NULL сохранялся NULL. При пересечении сдвиг не выполнен, обе исходные записи сохранились.

Chrome и Edge не запускались. Исправление не опубликовано, IIS и Beta ZIP не менялись. 5020 остаётся на отдельной сборке с выбором периода.

Итог финальной версии исходников:

- dotnet build Clayzor.sln -c Release --no-restore --nologo -clp:ErrorsOnly — успешно, 0 ошибок, 200 предупреждений (TestResults/f07-identity-build.log).
- dotnet test tests/Clayzor.Lib.Web.Controls.Tests/Clayzor.Lib.Web.Controls.Tests.csproj --no-restore --filter "FullyQualifiedName!~Browser" --logger "console;verbosity=normal" — 2587/2587 (TestResults/f07-identity-final-full.log).
- node --test по штатным *.test.mjs — 44/44 (TestResults/f07-identity-node.log).
- Все восемь новых сервисных регрессий прошли в финальном полном запуске. Реальные записи и триггеры в БД остаются непроверенными до согласованной стендовой строки. Новых Git-коммитов, публикаций и поставок не было.
## Публикация

В main сабмодулей по команде пользователя. Деревья каждого слияния совпадают с проверенными ветками.

- [Clayzor.Lib.Entities PR №27](https://github.com/Postnn/Clayzor.Lib.Entities/pull/27) — 9f2517d07452fd9cb1ea2e600b01fad946e9420f.
- [Kesco.App.Web.Inventory PR №56](https://github.com/Postnn/Kesco.App.Web.Inventory/pull/56) — 470ac427a30163a593ba2e11e7bd038fbba995f1.
- [Clayzor.Lib.Web.Controls.Tests PR №58](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/pull/58) — e8055cf446589a2b503fc96b667b967589be5e2f.

В суперпроекте закреплены эти SHA. Правка выбора периода, IIS, 5020 и Beta ZIP не менялись.
