# Handoff: развертывание Clayzor Inventory в IIS

## Цель и результат

Создан сайт `Clayzor` на порту `9080`, пул `Clay_Inventory`, публикация размещена в `C:\WWWROOT_CLAYZOR\Inventory`. Развертывание завершено.

## Выполнено

- Установлен `dotnet-10.0-windowshosting` 10.0.15 через Chocolatey; `AspNetCoreModuleV2` зарегистрирован.
- Выполнен Release `dotnet publish` из `src/Kesco.App.Web.Inventory` в целевой каталог.
- Разблокированы разделы IIS Windows/Anonymous Authentication.
- Пул настроен без управляемого CLR, Integrated, ApplicationPoolIdentity, x64.
- Выданы RX на публикацию и Modify на `logs` для `IIS AppPool\Clay_Inventory`.
- Созданы сайт, привязка `*:9080:` и входящее правило брандмауэра `Clayzor HTTP 9080`.
- Основная инструкция и журнал действий: `C:\WWWROOT_CLAYZOR\DEPLOYMENT.md`.

## Проверки

- `http://localhost:9080` с Windows-учетными данными: HTTP 200, HTML содержит Blazor и `Инвентаризация`.
- Анонимный запрос: HTTP 401.
- Сайт и пул: `Started`; брандмауэр: правило включено.

## Git и исходники

Коммитов не выполнялось. Правки исходников развертыванием не производились. В репозитории уже есть измененные файлы и другие неотслеживаемые данные; они не изменялись и не очищались.

## Нерешенные замечания

NuGet сообщил об известных уязвимостях существующих пакетов `SixLabors.ImageSharp 3.1.12` и `System.Security.Cryptography.Pkcs 10.0.7`. Подробные идентификаторы записаны в основной инструкции. Обновление зависимостей в задачу развертывания не входило.

## Следующее действие

Развертыванию действия не требуются. Для обновления приложения использовать раздел 7 `C:\WWWROOT_CLAYZOR\DEPLOYMENT.md`.

## Обновление: Windows impersonation для SQL

Исправлена ошибка `Login failed for user 'IIS APPPOOL\Clay_Inventory'` без выдачи прав пулу в SQL Server и без изменения БД.

Причины: потерянный `HttpContext` в интерактивном circuit и неверное чтение `Sql:UseWindowsImpersonation` из `web.config/appSettings`. В `Program.cs` добавлено явное чтение appSetting и resolver через HTTP/`AuthenticationStateProvider`; в `DbManager` — асинхронное разрешение identity перед операцией и `CreateIndependent`. Presence, ClayTreeView и theme store используют независимые подключения с тем же identity.

Финальная Release-публикация размещена в IIS. Браузер `/?id=1001` загрузил меню и 6 записей. `sys.dm_exec_sessions` для `w3wp` подтвердил login `OTR-AGENT-W-DEV\devadmin`, подключений пула нет.

Тесты: `DbManagerSeamTests` 9/9; полный набор 2120 passed / 5 failed / 1 skipped. Пять ошибок вызваны путями временного `test-artifacts` (отсутствие `clayDraftStore.js` и исходника layout), новых ошибок нет. Обычный Debug был заблокирован отдельным запущенным Inventory.exe; процесс не останавливался.

Подробности добавлены в раздел 9 `C:\WWWROOT_CLAYZOR\DEPLOYMENT.md`. Временные тестовые и браузерные файлы удалены. Коммиты не выполнялись.

## Обновление: диагностический PS-скрипт

Создан `C:\WWWROOT_CLAYZOR\Test-InventoryIIS.ps1` для read-only проверки IIS, ANCM, .NET 10, VC++, пула, сайта, web.config, ACL, брандмауэра и HTTP. Параметр `-CheckSql` дополнительно проверяет четыре SQL-подключения под учетной записью оператора.

Проверено на развернутом приложении: обычный запуск `OK=47; WARN=0; FAIL=0`, с `-CheckSql` — `OK=51; WARN=0; FAIL=0`, код возврата 0. При разработке исправлены чтение UTF-8 без BOM в Windows PowerShell 5.1, обращение к недоступной MWA-сборке и учет разблокировки IIS через location overrideMode=Allow.

Использование и ограничения записаны в раздел 10 `C:\WWWROOT_CLAYZOR\DEPLOYMENT.md`.

## Обновление: поддержка вложенного IIS-приложения

В `Test-InventoryIIS.ps1` добавлен `-ApplicationPath` для конфигурации `Clayzor/Inventory`. HTTP теперь проверяет `/Inventory/?id=1001`, physical path и пул читаются из вложенного приложения. Корень `/` обрабатывается через свойства сайта, потому что `Get-WebApplication` его не возвращает. Добавлена нормализация путей и исправлен фильтр runtime только на 10.x.

Локальный результат после исправления: `OK=48; WARN=0; FAIL=0`.

Удаленная конфигурация пользователя требует запуска с `-ApplicationPath "/Inventory"`. Ее ошибка 500.30 еще не диагностирована: следующий шаг — включить stdoutLogEnabled и прочитать последний ANCM-лог. Отсутствие firewall-правила не связано с localhost 500.30. Команды добавлены в раздел 11 основной инструкции.

## Обновление: 500.30 из-за Windows Event Log

По ANCM-логу пользователя подтверждено: приложение падает потому, что пул не может писать в источник `.NET Runtime`; исключение выбрасывает `EventLogLogger` при инициализации DataProtection/`UseAntiforgery`.

В исходный и локальный опубликованный `web.config` добавлено `Logging__EventLog__LogLevel__Default=None`. Права пула на Event Log не расширялись. Предупреждение DataProtection ephemeral keys не является причиной падения и оставлено как отдельная настройка.

Диагностический скрипт проверяет эту переменную (WARN при отсутствии). Локальная Release-публикация запущена, HTTP 200/401 подтверждены, итог `OK=49; WARN=0; FAIL=0`.

Для удаленного сервера пользователю дана ручная правка той же переменной и Restart-WebAppPool. Удаленный запуск после изменения пока не проверен. Подробности — раздел 12 основной инструкции.

## Обновление: постоянные Data Protection keys

По логам пользователя подтверждена потеря key ring из-за отсутствия профиля пула и последующая ошибка antiforgery token decrypt.

Для `Clay_Inventory` локально установлены `processModel.loadUserProfile=true` и `setProfileEnvironment=true`, пул перезапущен. Ключ реально создан в `C:\Users\Clay_Inventory\AppData\Local\ASP.NET\DataProtection-Keys` (1 XML). Диагностический скрипт проверяет обе настройки; итог `OK=51; WARN=0; FAIL=0`.

Для удаленного сервера даны те же команды. После смены key ring пользователю нужно удалить старые cookies или открыть приложение в инкогнито. Удаленный интерактивный запуск после изменения пока не проверен.

HTTPS port warning отмечен как отдельное неблокирующее предупреждение HTTP-only размещения. Подробности — раздел 13 основной инструкции.

## Обновление: явное файловое хранилище Data Protection

Пользователь сообщил, что loadUserProfile уже был включен. Чтобы не зависеть от фактического профиля процесса, в Program.cs добавлено `AddDataProtection().PersistKeysToFileSystem(...DataProtectionKeys).SetApplicationName(...)`.

Локально создан `C:\WWWROOT_CLAYZOR\Inventory\DataProtectionKeys`, выдан Modify пулу. После HTTP-запроса создан 1 XML; после Restart-WebAppPool HTTP 200 и тот же ключ (`Persisted=True`). Скрипт проверяет каталог/ACL и больше не требует профильные настройки. Итог `OK=51; WARN=0; FAIL=0`.

Для удаленного сервера нужна новая Release-публикация, создание каталога и Modify для пула; без новой DLL изменение не действует. После смены key ring нужны очистка старых cookies или инкогнито. Подробности — раздел 14 основной инструкции.

## Обновление: _content/Clayzor и nested base href

По запросу пользователя в RCL задан `StaticWebAssetBasePath=_content/Clayzor`. Ссылки обновлены в Inventory, MedicalTests, Users, ThemeStudio, JS imports, тестах и актуальных инструкциях. Исторические promts/_done не изменялись.

В Inventory App.razor базовый href вычисляется из Request.PathBase. Локально проверены корень и временное вложенное `/Inventory`: все CSS/JS 200, base `/Inventory/`, реальный интерактивный грид загружен. Временные приложение/пул удалены, ACL и корень восстановлены.

Сборка решения 0 ошибок. Полный набор 2120/5/1 — прежние 5 path-dependent ошибок временного artifacts. Диагностика расширена статическими ресурсами: `OK=54; WARN=0; FAIL=0`. Временные build-artifacts удалены.

Удаленному серверу требуется новая Release-публикация. Подробности — раздел 15 основной инструкции.

## Обновление: автоматический URL dynamic grid по PathBase

Устранен жесткий `/?id=N` в InventoryMenuUrlBuilder. InventoryMainMenu передает NavigationManager.BaseUri через composer; builder формирует `/?id=N` в корне и `/Inventory/?id=N` во вложенном приложении без хардкода. Остальные URL-контракты сохранены.

Добавлен nested unit-тест. Профиль меню/home/navigation: 33/33. Реальные Chrome-переходы 1001→1012 успешны в корне и `/Inventory`, PageTitle меняется на Телефонные номера. Временная nested-конфигурация и артефакты удалены, root HTTP 200.

Документация Inventory и раздел 16 основной инструкции обновлены. Удаленному серверу нужна новая Release-публикация.

## Обновление: переключатель плотности Compact/Comfortable

Реализованы общие `ClayDensityPreference/Catalog/State/Selector`, JS apply через `data-density`, SQL-параметр `ClayDensity` в существующем доверенном хранилище и центральные CSS-токены. Inventory default Compact (11/22/24 px), остальные приложения Comfortable (14/32 px). Переносы текста не менялись — nowrap отменен по требованию пользователя.

Проверки: профиль 34/34; полный набор 2129/5/1 с прежними пятью artifacts-path ошибками; solution build 0 ошибок; реальный Chrome переключает 11/14 px, EquipmentForm имеет input и ClaySelect 24 px; диагностика `OK=55; WARN=0; FAIL=0`.

Важно: локальная БД не подтвердила запись ClayDensity. Пользователь сообщил, что добавил параметр, вероятно на тестовом сервере. После публикации на сервере обязательно проверить фактическую запись и восстановление режима. Не выдавать SQL persistence за подтвержденный локально.

Документы FORM-08, Controls AGENTS, project.md и inventory-menu.md обновлены. Подробности — раздел 17 основной инструкции. Новые изменения плотности пока не коммитились.

## Текущий запуск Inventory: порт 5020

По требованию пользователя прежний Debug Inventory (PID 84764) остановлен. Актуальная Release-публикация запущена на `http://localhost:5020` из `C:\WWWROOT_CLAYZOR\Inventory`.

Текущая фоновая задача `bash-vspaw3yq`, PID 87188. Проверены HTTP 200 для страницы `/?id=1001`, общего CSS и clayDensity.js; Chrome загрузил «Оборудование» и грид. Не останавливать процесс при продолжении работы пользователя. Подробности — раздел 18 основной инструкции.

## Обновление: порядок действий и иконка справки

ClayFormActions централизованно задает порядок Тема → Плотность → Справка (?). Убраны отдельные дубли плотности в Inventory layouts/меню. Для отсутствующей справки текст заменен HelpOutline + aria-label Справка; клик показывает Snackbar «Справка не настроена». В ClayButton добавлен AriaLabel с fallback к Text. Перед ? явный ms-2=8 px.

Профиль 14/14. Реальный Chrome на 5020 подтвердил порядок, отступ и сообщение. Release опубликован, текущий PID 87188, задача `bash-vspaw3yq`. Подробности — раздел 19 основной инструкции.

## Beta-пакет и финальные UI-правки

Меню темы/плотности компактны; галка центрирована через flex на mud-menu-item-text и нормализацию line-height SVG. Повторная визуальная и computed-проверка пройдена (centerDelta≈0.008).

Создан проверенный `C:\WWWROOT_CLAYZOR\Clayzor.Inventory.Beta.zip` (2581 файл, 53.63 МБ), SHA-256 `41AE26A0E6DB255810185E526D0903D40A4F8086EBEA7D288201EE39649A2657`. Логи и DataProtectionKeys исключены, обязательные файлы присутствуют. Временный staging и снимок удалены.

Текущий Inventory на 5020: PID 145592, задача `bash-0kdksbd9`. Отложенный план синхронизации окон записан в `promts/INVENTORY_PREFERENCE_SYNC.md`. Подробности — разделы 20–21 основной инструкции.

## Обновление: SQL-ошибка и Compact ClayTree

EquipmentForm alert теперь показывает фактическое SqlException.Message. Compact-дерево получило строку 22 px, иконки 18 px, уровни 7 px. Фильтр TerritorialEntitySearch вынесен первым в общую панель перед Add/Refresh через ShowFilterToolbar=false и публичные OpenFilterDialogAsync/ClearFilterAsync/HasActiveFilter.

Проверки: целевые 3/3; полный набор 2131/5/1 с прежними artifacts-path ошибками. Browser подтвердил размеры и открытие фильтра. Дополнительно исправлены fixtures ClayDensityState и ожидание Snackbar недоступной справки.

Текущий процесс 5020: PID 16840, задача `bash-p58dzyd1`. Подробности — раздел 22 основной инструкции.

## Обновление: Compact гридов/форм и полный SQL-формат

Исправлены все последние замечания: SQL-текст EquipmentForm сохраняется во всех обработанных загрузках/записях и передаётся в ClayErrorBar; ReportOperationFailure сохраняет SQL/connection/params при wrapper. Корневой AGENTS.md требует единый формат с Exception.ToString() в Debug и Release.

Compact: ячейки 6 px, service 4 px, действия 18/16 px, toolbar 32/24 px, три вида диалогов фильтра получили общий clay-filter-dialog, radio 22/16 px, единый form gap 4 px. Comfortable проверен отдельно. Внешний фильтр дерева получил ActiveFilterCount/FilterTooltip, бейдж и очистку; иконки панели 18/16 px. EquipmentIns footer удалён.

Проверки: профиль 255/255; полный набор 2139 passed, 0 failed, 1 skipped. Solution build в build/validation-artifacts — 0 ошибок; обычные Debug DLL блокировались запущенными MedicalTests/Users. Chrome подтвердил computed-размеры, оба режима, диалоги, реальный фильтр дерева и ширину 375 без горизонтального переполнения.

Текущий Release 5020: PID 84404, задача bash-t6hauavw. Beta ZIP обновлён: 2579 файлов, 53.62 МБ, SHA-256 D94D8A4A46C8773C2B6386A94B057A78F3E8156576E08EE55CC57DE861A0AA8F. Логи/keys исключены. Подробности — раздел 23 основной инструкции. Изменения пока не коммитились. SQL persistence ClayDensity на Beta всё ещё требует проверки.

## Обновление: исправление замечаний 1/4/6/7/8/11/12/13

SQL: ReportOperationFailure удалён из EquipmentForm, исходные ClayErrorService/ClayErrorBar не изменяются; DbManager сохраняет полный состав. Новый тест реального пути проверяет message/query/params/connection/exception. AGENTS запрещает перезапись SQL-контекста.

Tel: пустые ParallelCalls/GroupMembers не создают грид/рамку; gap Compact 4 px. Пустые footer создания скрываются централизованным CSS; Compact 2×8 px. Бейдж дерева 14/9 px (учтён transition 0,3 s), заголовки форм/диалогов 12/18 px. Тема/плотность читаются в App.razor до Routes; исходный HTML modern:light без classic:light, Chrome Modern.

Проверки: профиль 166/166; полный 2139/0/1; solution isolated build 0 ошибок. Release PID 90020, задача bash-a92ypvob. ZIP 2579 файлов, 53.62 МБ, SHA-256 473076ED293A84D2BE954DD99172DE543738090479507C553FD96D840445BAB4. Распакованный Inventory 159.43 МБ: runtimes 66.61, wwwroot 33.23; ZIP не вырос. Подробности — раздел 24 инструкции. Не коммитировано. ClayDensity SQL persistence на Beta остаётся проверить.

## Обновление: локальный IIS OutOfProcess

Исходный и опубликованный web.config переведены на OutOfProcess. Пул Clay_Inventory перезапущен, отдельный dotnet-процесс запущен, localhost:9080 HTTP 200. Test-InventoryIIS.ps1 получил HostingModel=OutOfProcess по умолчанию; итог OK=55/WARN=0/FAIL=0.

Beta сообщает 502.5 при пустом stdout. Точная причина не подтверждена; локальный OutOfProcess работает. В инструкции раздел 25 содержит команду чтения событий IIS AspNetCore Module из Application. Не повышать startupTimeLimit без события. Следующее действие — получить ANCM event Beta. Для win-x64 рекомендована будущая публикация `-r win-x64 --self-contained false`; пока не применялась.

## Обновление: окончательное исправление мигания темы

Подтверждён пробел прежней проверки: prerender Modern, но interactive circuit начинал Classic. Реализованы PersistentComponentState в Inventory App и RestorePersisted в Theme/DensityState; Host повторно не читает хранилище. Тесты подтверждают отсутствие повторного Load.

CDP screencast локального IIS зафиксировал 54 кадра: Modern сохраняется до/во время/после загрузки, Classic отсутствует. Полный набор 2141/0/1. IIS OutOfProcess диагностика 55/0/0. Release 5020 PID 15372, задача bash-m98w0chv. ZIP обновлён: 53.62 МБ, SHA-256 522B77441C2F53A4C60BA2061583E4CEE59C62432F59AAE26F257FED85D59C1F. Подробности — раздел 26. Не коммитировано.

## Обновление: индикатор загрузки больше не меняет тему

Persistence перенесён из App в ClayThemeHost внутри Routes; App загружает prerender, Host синхронно восстанавливает interactive. Ctrl+F5 на IIS проверен screencast 29 кадров: Modern зелёный сразу, включая рамку индикатора, Classic/orange отсутствует. Полный набор 2141/0/1, IIS 55/0/0. Release 5020 PID 76796, задача bash-be2jib2i. ZIP 53.62 МБ, SHA-256 40BABC8B84EE9F0BE2A9FA6185BA87418D9BA7FAD1C50C64E995D66497BFE247. Подробности — раздел 27. Не коммитировано.

## Обновление: централизованный индикатор загрузки ClayForm

Реализован общий `ClayFormBusyScope` в `ClayEntityForm`: дочерние ClayGrid/ClayTreeView получают его через CascadingValue и регистрируют блокирующие операции арендами со счётчиком. Один overlay остаётся до завершения последней операции; повторный Dispose аренды безопасен; дочерние операции до 120 мс не показывают индикатор. Первичная загрузка/сохранение EquipmentForm переведены на `Loading`/`LoadingText`, локальный MudOverlay удалён. Вне формы грид/дерево сохраняют локальный overlay; раскрытие и догрузка узла дерева не блокируют форму. Разные формы имеют независимые scope.

Добавлены 6 тестов параллельных/коротких операций, повторного Dispose, независимости и единого overlay. Два существующих теста адаптированы: reflection дерева получил `localOnly`, форма с MudOverlay освобождается через `await using`. Полный набор: **2147 passed, 0 failed, 1 skipped**. Обычная сборка с project references была заблокирована DLL запущенного Kesco.App.Web.Users (PID 65604); процесс не останавливался, применён штатный `-p:BuildProjectReferences=false`.

Release опубликован в `C:\WWWROOT_CLAYZOR\Inventory`. IIS OutOfProcess: **OK=55, WARN=0, FAIL=0**. Chrome на IIS: EquipmentForm, dynamic grid и дерево имеют максимум один видимый busy overlay; две одновременно открытые EquipmentForm независимы; ширина 375 px — `scrollWidth=innerWidth=375`, у формы 4 грида. Временный диагностический скрипт удалён.

Дополнительный Release на 5020: PID **37856**, задача `bash-j18ybb9r`. Beta ZIP обновлён: **2579 файлов, 53,62 МБ (56 227 856 байт)**, SHA-256 `95EF2A8FB22AA49E15866287F372772A7CB9BD19B177DF88212B54D0C0D44EF7`; logs/DataProtectionKeys исключены. Подробности — раздел 28 `C:\WWWROOT_CLAYZOR\DEPLOYMENT.md`. Изменения не коммитились. Beta 502.5 и SQL persistence ClayDensity остаются отдельными неподтверждёнными вопросами.

## Фиксация накопленных изменений

Перед коммитом выполнен `git fetch --prune`: чужих удалённых коммитов во всех репозиториях нет. Документация этапов включена в коммит суперпроекта. Сабмодули закоммичены и отправлены в их `origin/main`:

- `Clayzor.Lib.Web.Controls` — `96f4c89` «Уточнить Compact, тему и общий индикатор формы»;
- `Kesco.App.Web.Inventory` — `7875af5` «Исправить SQL-ошибки, тему и индикатор Inventory»;
- `Clayzor.Lib.Web.Controls.Tests` — `a30f846` «Проверить Compact, тему и индикатор формы».

Посторонние неотслеживаемые файлы в `build/` и `promts/` в коммит не включались. Суперпроект фиксирует эти три ссылки на сабмодули и документацию; отдельный merge не требуется, поскольку работа велась непосредственно в `main` без расхождения с удалённой веткой.

## Обновление: прозрачная отложенная загрузка и стабильная панель команд

По итогам визуальной приёмки общий overlay `ClayEntityForm` больше не использует `DarkBackground`. Первичная загрузка и сохранение через `Loading`, как и дочерние операции `ClayFormBusyScope`, показывают индикатор только после 120 мс; короткая операция не создаёт вспышку. Содержимое не затемняется, блокировка ввода сохраняется.

Добавлен `ClayEntityForm.ToolbarVisible` (по умолчанию `true`). В EquipmentForm параметр равен `_model is not null`, поэтому до модели скрыта вся панель: команды записи, тема, плотность и справка. После загрузки она появляется один раз в окончательной раскладке, кнопки не смещаются. Другие формы без параметра сохраняют прежнее поведение.

Добавлены проверки короткой первичной загрузки и скрытия всей панели. Полный набор после финального повторного запуска: **2149 passed, 0 failed, 1 skipped**. Первичный HTML EquipmentForm не содержит toolbar и кнопку темы. Release опубликован на 5020 и IIS 9080; текущий PID 5020 — **53884**, задача `bash-djskvz54`. Изменения приняты пользователем. Beta ZIP этим этапом не обновлялся.

## Фиксация прозрачной загрузки и ToolbarVisible

Удалённые ветки перед коммитом синхронны, чужих изменений нет. Опубликованы коммиты: Controls `78d935e`, Inventory `e537dd5`, Tests `47acef4`. Первый push Inventory завершился SSL-handshake ошибкой, повторная отправка успешна. Суперпроект фиксирует эти ссылки и документацию; отдельный merge не требуется, работа велась в `main`.

## Обновление: локальный IIS и Beta артефакт win-x64

Git завершён: Controls `78d935e`, Inventory `e537dd5`, Tests `47acef4`, суперпроект `46663aa`; все отправлены в `origin/main`. Отдельный merge не требовался.

Выполнена чистая framework-dependent публикация `dotnet publish -c Release -r win-x64 --self-contained false`. Первый запуск с `--no-restore` не выполнен из-за отсутствия `net10.0/win-x64` в project.assets.json; обычный restore SDK создал RID-цель, версии зависимостей не менялись. Публикация собрана в отдельный staging и синхронизирована с `C:\WWWROOT_CLAYZOR\Inventory` с сохранением logs/DataProtectionKeys. Старые Linux/macOS runtime удалены из развёртывания. Staging удалён.

Локальный IIS OutOfProcess: **OK=55, WARN=0, FAIL=0**. EquipmentForm открывается, один отложенный overlay подтверждён. Release win-x64 на 5020: PID **119040**, задача `bash-18b2vrtv`. Распакованное приложение: **100,27 МБ**, runtime-каталоги только `win` и `win-x64`.

`C:\WWWROOT_CLAYZOR\Clayzor.Inventory.Beta.zip` пересобран: **2490 записей, 33,52 МБ (35 143 222 байта)**, SHA-256 `4E53D8106DD3080D0008003A51C1704D6538F74F7E4249448C4BF469531C2515`. Проверка ZIP: обязательные DLL/EXE/runtimeconfig/web.config присутствуют, чужие runtime=0, logs/DataProtectionKeys=0. Подробности — раздел 30 основной инструкции. Эта документация появилась после коммита `46663aa` и пока не коммитилась.

## Обновление: полный SQL-формат и загрузка всех форм

По реальному скриншоту EquipmentForm подтверждена подмена формата: `_loadError` выводил только `SqlException.Message` в локальном MudAlert. Причина отсутствия общей панели найдена в DALC: непараметризованный `RunAsync(action)` маршрутизировал только connectivity, а `EquipmentFormService.GetFormDataAsync` использует `QueryMultipleAsync` внутри этого пути.

Добавлена `DbManager.RunAsync(sql, parameters, action)`: после освобождения gate любая SQL-ошибка batch передаётся в ISqlErrorHandler с SQL, параметрами, строкой подключения и Exception. Подключены EquipmentFormService и оба batch PhoneFormService. В EquipmentForm локальный текстовый alert удалён; сохранена отдельная кнопка Retry, ошибка выводится только общим ClayErrorBar. Утверждённая разметка ClayErrorBar не менялась.

Тесты `ClayErrorOperationDetailsTests` покрывают прямой batch и полный состав. EquipmentForm-тесты проверяют общий ClayErrorBar и отсутствие дублирующего текста в форме. Целевые DALC/ошибки: 25/25; EquipmentForm SQL: 3/3.

Индикатор применён ко **всем 15** самостоятельным формам Inventory с ClayEntityForm, а не только EquipmentForm. Пять собственных MudOverlay (EquipmentIns, ModelEquipmentForm, Net, Tel, PhoneTemplateForm) удалены; локальные MudProgressLinear форм заменены общим отложенным прозрачным overlay. Chrome подтвердил общий индикатор ModelEquipmentForm; быстрые EquipmentIns/PingHost без вспышки. Сборка Inventory успешна.

Финальный полный набор: **2149 passed, 1 failed, 1 skipped**. Единственный `BusinessDayRollover_RefreshesOverdueAndSimBlockWithoutReload` падает на прежнем таймере (`sim-block-warning` не исчезает); он не относится к изменённым путям и не ослаблялся.

IIS win-x64 обновлён. Beta ZIP: **2490 записей, 33,51 МБ (35 141 323 байта)**, SHA-256 `65808A21F5F809F612F3622DE32E60780A3A478089793A3054790F8403C4BAAC`; foreign runtime/logs/keys=0, обязательные файлы присутствуют. Release 5020: PID **25144**, задача `bash-c37t1ao7`. Подробности — раздел 31 основной инструкции. Эти изменения и документация пока не коммитились.

## Обновление: черновик на Production loopback

По скриншоту EquipmentForm подтверждена ошибка открытия защищённого черновика. В логе JS `fetchRamKey` получал отказ. Причина: JS разрешал HTTP на localhost, а `DraftKeyEndpoint.HasAllowedTransport` разрешал такой вызов только в Development. Production 5020 возвращал 403 до выдачи ключа.

Серверный контракт приведён к JS: HTTPS либо HTTP с фактического loopback независимо от окружения; не-loopback HTTP по-прежнему 403. Origin, marker, authenticated employee и остальные проверки не ослаблены. Тесты `DraftKeyEndpointTests` обновлены: Production loopback=200, Production remote=403. Профиль ключа: 22/22.

После win-x64 публикации браузерная проверка EquipmentForm id=5 на **5020 и 9080**: `POST api/drafts/key` → **200**, ключ 32 байта, предупреждений черновика и сообщения о дочернем редакторе нет. Текущий Release 5020: PID **74496**, задача `bash-cb4fa4hc`.

Полный набор: **2150 passed, 1 failed, 1 skipped**; остаётся только ранее отмеченный `BusinessDayRollover` на таймере, новых ошибок нет. Beta ZIP обновлён: 2490 записей, **33,51 МБ (35 141 356 байт)**, SHA-256 `122174A7539ECCEF1F60E79A4F52A3AB5C8BF72FF2531FC88D41F012D1D6BD14`; foreign runtime/logs/keys=0. Подробности — раздел 32 основной инструкции. Изменения не коммитились.

## Обновление: ClayDraft:Enabled в web.config

Реализован глобальный переключатель черновика без БД: `ClayDraftSettings` в Web.Settings и `BindClayDraftSettings()` читают `ClayDraft:Enabled` именно из appSettings web.config через ConfigurationManager, с fallback в IConfiguration. По умолчанию `true`. В Inventory web.config добавлен ключ `true`.

При `false` ClayDraftService создаёт локальные пустые регистрации `disabled:*` и не вызывает JS. Save/ApplyRaw возвращают нулевые/пустые результаты; readiness Complete, health Healthy, command gates проходят; editor close не содержит raw; recovery candidates пусты. Discard/Close/Release/Dispose не обращаются к IndexedDB, поэтому старые черновики не удаляются. Прикладные 13 потребителей не изменялись.

Первая браузерная проверка выявила, что AddXmlFile сам не раскладывает appSettings в `ClayDraft:Enabled`; исправлено через ReadAppSettingFromWebConfig. После повторной публикации на **5020 и 9080**:
- `true`: EquipmentForm редактируется без alert, запрос ключа 1;
- `false`: EquipmentForm редактируется без alert, запрос ключа 0.
Финальное deployed/source значение возвращено `true`.

Новые тесты `ClayDraftDisabledTests`: 3/3, включая Strict JS с нулём вызовов и отсутствие удаления старого хранилища. Полный набор: **2153 passed, 1 failed, 1 skipped**; только ранее известный BusinessDayRollover.

IIS/Release win-x64 обновлены, Release 5020 PID **20980**, задача `bash-d80q330v`. Beta ZIP: 2490 записей, **33,51 МБ (35 142 208 байт)**, SHA-256 `BF9C8CC5872447E58B107D605D3EF644DE78A55C09AB3094018605687CA82C73`; foreign runtime/logs/keys=0. Подробности — раздел 33 основной инструкции. Изменения не коммитились.

## Фиксация SQL batch, общего индикатора и отключаемого черновика

Документация обновлена: FORM/DR-01, карта конфигурации, Controls/DALC/Web.Settings AGENTS, `docs/equipment-form.md`, разделы 31–33 основной IIS-инструкции. Чужих удалённых коммитов нет. Все сабмодули отправлены в `origin/main`:

- DALC — `c779676` (SQL batch с контекстом);
- Web.Settings — `797aa54` (`ClayDraft:Enabled`);
- Controls — `684a9f7` (no-op режим черновика);
- Inventory — `c111bc9` (15 форм, SQL batch, loopback key, web.config и документация);
- Tests — `a5824ce` (SQL batch, key transport, disabled draft).

Суперпроект фиксирует ссылки и общую документацию. Отдельный merge не требуется: работа велась непосредственно в `main` без расхождения. Полный набор перед фиксацией: 2153 passed, 1 failed, 1 skipped; единственный сбой — отдельно задокументированный BusinessDayRollover. Beta ZIP win-x64 SHA-256 `BF9C8CC5872447E58B107D605D3EF644DE78A55C09AB3094018605687CA82C73`.

## Повторная приёмка EquipmentForm по legacy-логике

Проверка выполнена после коммита `ddd8bcd`, без изменения кода и без записи в БД. Профиль `FullyQualifiedName~Equipment`: **661 passed, 0 новых ошибок**; единственный сбой остаётся `BusinessDayRollover_RefreshesOverdueAndSimBlockWithoutReload` (661 passed, 1 failed, всего 662).

Реальный Chrome, `http://localhost:5020/Equipment/EquipmentForm?id=5`:
- загрузка: SN=`CLAY_TEST_GRID_REFRESH`, 4 грида, toolbar присутствует, ошибок нет;
- изменение SN добавляет ровно одну отметку несохранённого поля;
- «Отмена» показывает диалог несохранённых изменений; «Продолжить редактирование» сохраняет ввод;
- повторная «Отмена» → «Отменить мои изменения и загрузить из БД» возвращает исходный SN и снимает отметку, без Save;
- Enter из SN переводит фокус на `main.writeoff-date`, не открывает диалог и не запускает команду;
- «Новое расположение» открывается из грида, «Отмена» закрывает дочерний редактор без записи;
- 375 px: `scrollWidth=innerWidth=375`, overlay и alert после операций отсутствуют.

Методика RAM reload скорректирована: Page.reload с принятым beforeunload создаёт новый RAM-документ, поэтому восстановление после такого reload не ожидалось. Отдельная reconnect-проверка черновика в этой приёмке не выполнялась. Изменений кода нет; временный CDP-скрипт удалён.

## Исправление теста смены бизнес-дня

Причина единственного сбоя `BusinessDayRollover_RefreshesOverdueAndSimBlockWithoutReload` найдена в тестовом `EquipmentDayClock`: он хранил только один `DayTimer`. Heartbeat-таймер `ClayPresencePanel`, созданный через общий `TimeProvider`, перезаписывал таймер EquipmentForm, поэтому `Tick()` не вызывал watch смены бизнес-дня. Производственный `PeriodicTimer` проверен отдельным probe и работает; диагностический probe и временные изменения производственного кода удалены.

В `EquipmentFormTests.cs` fake `EquipmentDayClock` теперь хранит список всех созданных таймеров, а `Tick()` вызывает каждый из них. Производственная логика EquipmentForm и ClayPresencePanel не изменялась. Целевой тест: **1/1 passed**. Полный набор: **2154 passed, 0 failed, 1 skipped, всего 2155**. Повторная браузерная приёмка после test-only исправления не требуется; предыдущая реальная проверка EquipmentForm id=5 остаётся действительной.

Release 5020 продолжает работать: PID **20980**, задача `bash-d80q330v`, `ClayDraft:Enabled=true`. Beta ZIP не пересобирался, поскольку производственные файлы не изменились; SHA-256 остаётся `BF9C8CC5872447E58B107D605D3EF644DE78A55C09AB3094018605687CA82C73`. Это исправление теста и документация пока не коммитились. Подробности — раздел 35 основной инструкции.

## Плотность кнопок ClayGrid

Браузер до исправления подтвердил, что Compact не менял toolbar (26×26/20 px), меню колонок (22×22/20 px) и фильтр-трей (20×20/20 px), хотя кнопки строк уже были 18×18/16 px. В общий корневой класс `clay-grid` добавлены централизованные Compact-правила для toolbar, заголовков и треев: 18×18 px, иконка 16 px, padding 1 px, включая переопределение inline `min-width`. Пагинация сохраняет 24×24 px, иконка уменьшается до 16 px. Comfortable не изменён.

Проверки: профильные 15/15; полный набор **2155 passed, 0 failed, 1 skipped, всего 2156**. Release win-x64 собран. Chrome на 5020 и IIS 9080 подтвердил размеры в обоих режимах; на 375 px `document.scrollWidth=innerWidth=375`, у грида `clientWidth=scrollWidth=363`. Снимки Compact и Comfortable проверены. Временный CDP-скрипт и staging удалены.

Первая полная сборка с project references остановилась на DLL запущенного Kesco.App.Web.Users PID 65604; процесс не останавливался, Controls/Inventory собрались, тесты выполнены с `-p:BuildProjectReferences=false`. Локальный IIS имеет корневой сайт Clayzor на 9080, поэтому проверочный URL — `http://localhost:9080/?id=1001`, без `/inventory`.

Текущий Release 5020: задача `bash-2xt6b6c9`, запуск PID **65404**. IIS Clay_Inventory запущен и обновлён. Beta ZIP этим исправлением не обновлялся и его пока не содержит. Подробности — раздел 36 основной инструкции.

## Фиксация плотности кнопок и таймеров

Перед фиксацией выполнен `git fetch --prune` в суперпроекте, Controls и Tests: чужих удалённых коммитов нет, все `main` синхронны с `origin/main`. Опубликованы Controls **`9b2af2d`** «Учесть плотность для кнопок ClayGrid» и Tests **`ed59bb4`** «Проверить плотность кнопок и таймеры EquipmentForm». Суперпроект фиксирует эти ссылки, `docs/agents/grid.md` и данный handoff. Отдельный merge не требуется: работа велась непосредственно в `main` без расхождения. Посторонние неотслеживаемые файлы не включались.


## Раздельные SQL Server и OTR-AGENT

Цель этапа: приблизить локальный стенд к Beta, где Справочники и Документы находятся не на сервере Инвентаризации. `DS_resource`, `DS_person`, `DS_doc` переведены на OTR-AGENT с указанной SQL-аутентификацией; `DS_user` сохраняет localhost и Windows Integrated Auth. Секрет в handoff не записывается.

На локальном SQL Server `OTR-AGENT-W-DEV` создан linked server `OTR-AGENT` через MSOLEDBSQL и mapping на удалённую SQL-учётную запись. Прямое подключение, `sp_testlinkedserver`, чтение Справочников/Документов и два договорных запроса через localhost успешны.

В DALC добавлен `DbManager.FormatDistributedQuery`: `{0}.` получает Data Source DS_resource, `{1}.` — DS_doc; скобки/escaping централизованы, CreateIndependent наследует настройки. Program.cs читает Data Source через SqlConnectionStringBuilder. Пять DS_user SQL-шаблонов переведены на форматные имена: два чтения договора, проверка лица ПДн, обычное и enlisted обновление бухучёта. Прямые DS_person/DS_doc запросы не изменены.

Проверки: Inventory build успешен, профиль **80/80**, полный набор **2159 passed, 0 failed, 1 skipped, всего 2160**. Release win-x64 опубликован на 5020 и IIS 9080. Реальный EquipmentForm id=9: 5 гридов, нет SQL-ошибок, редактор SIM открылся и закрыт через Отмена без записи. Полный состав правил и T-SQL без секрета — раздел 38 `C:\WWWROOT_CLAYZOR\DEPLOYMENT.md`.

Текущий Release 5020: задача `bash-ddd837ke`, запуск PID **5112**. Beta ZIP не пересобирался; перед Beta-развёртыванием необходимо настроить linked server на DS_user и фактические строки подключения. Изменения DALC, Entities, DBSelect, Inventory, Tests и документации не коммитились. Временные CDP-скрипты и staging удалены; `git diff --check` во всех затронутых репозиториях чист.


## Фиксация раздельных SQL Server

Перед коммитом выполнен `git fetch --prune` в суперпроекте и пяти затронутых сабмодулях: чужих удалённых коммитов нет, все ветки `main` синхронны. В `origin/main` отправлены:

- DALC — **`3fbbc15`**, форматирование распределённых SQL;
- Entities — **`ccfd6a5`**, форматные имена и оба пути бухучёта;
- DBSelect — **`ae422cd`**, выбор договоров;
- Inventory — **`9f61428`**, конфигурация OTR-AGENT и применение форматирования;
- Tests — **`d7a65ff`**, проверки форматирования.

Суперпроект фиксирует ссылки, `docs/agents/project.md` и handoff. Отдельный merge не требуется, работа велась непосредственно в `main`. Посторонние неотслеживаемые файлы не включались.


## Beta ZIP после раздельных SQL Server

Выполнена чистая Release win-x64 публикация после суперпроекта `502cd3d`. `C:\WWWROOT_CLAYZOR\Clayzor.Inventory.Beta.zip` пересобран: **2490 записей, 33,52 МБ (35 143 444 байта)**, SHA-256 **`D281475FF91F05CEED0D5A075277EC354631C5557708BA1B0289A71581714451`**. Обязательные файлы присутствуют, logs/DataProtectionKeys=0, не-Windows runtime=0, конфигурация DS_user/OTR-AGENT подтверждена. Staging удалён.

Перед Beta обязательно выполнить раздел 38 основной инструкции: фактические строки DS_resource/DS_person/DS_doc и linked server на SQL Server DS_user. Изменение handoff после коммита `502cd3d` пока не коммитилось. Release 5020 продолжает работать в задаче `bash-ddd837ke`.


## Откат vwRouters и базовая панель EquipmentForm

По уточнению пользователя временное удаление BGP/RouterID откачено полностью: SQLQueries, RouterColumns, EquipmentRouterInfo и тесты вернулись к состоянию `ccfd6a5`; профиль EquipmentRouterReadOnlyTests 2/2, diff Entities и Tests по этим файлам чист.

Отдельно исправлена первая загрузка EquipmentForm. До правки Chrome: toolbar=0, кнопок=0, пустой лист; Tel: toolbar=1, кнопок=7. Удалены EquipmentForm ToolbarVisible и дополнительный @if вокруг ClayToolbar. Теперь с первого кадра 8 кнопок, контент загружается позже, overlay отложенный. Добавлен InitialLoad_ShowsBaseToolbarBeforeModel. Два Retry-теста ограничены `.clay-entity-form-content button` из-за одноимённой toolbar-команды.

Проверки: целевые 16/16, Retry+initial 3/3, полный набор **2160 passed, 0 failed, 1 skipped, всего 2161**. Release 5020 задача `bash-gvwg100p`, PID **38328**; IIS обновлён. Beta ZIP: 2490 записей, **33,52 МБ (35 143 295 байт)**, SHA-256 **`742295E7E285E523689432040D8CBA4205AEC1C3EDDA71E4ABE6484D086B0EBE`**; обязательные файлы есть, logs/keys=0, не-Windows runtime=0. Подробности — раздел 41 основной инструкции. Изменения не коммитировались.


## Централизованная пустая первичная загрузка форм

Промежуточное восстановление видимой базовой панели EquipmentForm отменено как неверно понятое требование. Итоговое правило находится в `ClayEntityForm`: до первого завершения Loading не рендерятся toolbar, ChildContent и Footer; остаётся общий отложенный overlay. После готовности области появляются один раз и не скрываются при сохранении. Локального ToolbarVisible в EquipmentForm нет. Duty и EquipmentIns начинают Loading=true; Duty LoadAsync больше не блокируется собственным начальным _loading.

Chrome: EquipmentForm 0 кнопок/пустой контент → 8; Tel 0/пусто → 9; Duty заголовок скрыт до готовности → 5 кнопок. Скриншоты проверены. Профильные 163/163, затронутые Tel 3/3, полный набор **2161 passed, 0 failed, 1 skipped, всего 2162**.

Release 5020: задача `bash-iknozu3b`, PID **153748**; IIS обновлён. Beta ZIP: 2490 записей, **33,52 МБ (35 143 444 байта)**, SHA-256 **`C1784E31C3C78F281DBC6D25CECF81995BE1C88E6DA00D05D74C81D9E8FC991F`**; обязательные файлы есть, logs/keys=0, не-Windows runtime=0. Подробности — раздел 42 основной инструкции. Изменения Controls, Inventory, Tests и общей документации не коммитировались. Временные скрипты и staging удалены; `git diff --check` во всех затронутых репозиториях чист.


## Фиксация единой первичной загрузки форм

Чужих удалённых коммитов нет. В `origin/main` отправлены Controls **`3c92367`**, Inventory **`b0cf4aa`**, Tests **`c591ef0`**. Суперпроект фиксирует ссылки, `docs/agents/forms.md` и handoff. Работа велась непосредственно в `main`, отдельный merge не требуется. Посторонние неотслеживаемые файлы не включались.


## Быстрый поиск и меню ClayTreeView

После коммита `0497b8c` добавлены общий `ClayTreeQuickSearch`, `ClayTreeView.QuickSearchAsync` и partial `ClayTreeView.QuickSearch.cs`. Поле подключено к панели территорий перед фильтром. Используется существующий серверный фильтр с предками/MaxFilterRecords; поиск по TextColumn сочетается с пользовательским фильтром через AND, очистка восстанавливает прежний режим, ревизия отбрасывает устаревший ответ.

Chrome: «Макао» → Азия/Аомынь (Макао), найдено 1, ошибок нет; очистка восстанавливает корни. 375 px без переполнения; поле/действия переносятся, заголовок не обрезан. Исправлен CSS выбранного меню: только `selected > row`, без всех потомков. Снимки проверены.

Проверки: QuickSearch+selected CSS **3/3**, полный набор **2164 passed, 0 failed, 1 skipped, всего 2165**. Release 5020 задача `bash-ubbszzk0`, PID **44300**; IIS обновлён. Beta ZIP: 2490 записей, **33,52 МБ (35 146 456 байт)**, SHA-256 **`522DF097FEBC48F5C6837758755685088A2E84A9A8B74881213E0157A42DEC5A`**; обязательные файлы есть, logs/keys=0, не-Windows runtime=0. Подробности — раздел 44. Изменения Controls, Inventory, Tests пока не коммитировались.


## Пометки быстрого поиска ClayTreeView

Цель этапа: быстрый поиск должен показывать те же `(!)` и `(отфильтровано)`, что настраиваемый фильтр. Причина подтверждена в общем `IClayTreeView.MarksVisible`: учитывался `_filterRoot`, но не `_quickSearchText`. Исправление ограничено `ClayTreeView.Filter.cs`: `(IsFilterActive || HasQuickSearch) && !_isDefaultOnly`. Добавлен тест `QuickSearch_WithoutCustomFilterShowsAndHidesMarks`; прикладные формы не менялись.

Проверки: `ClayTreeQuickSearchTests` — **3/3**; полный набор — **2165 passed, 0 failed, 1 skipped, всего 2166**. Обычная сборка с project references была заблокирована DLL запущенного Kesco.App.Web.Users PID 65604; процесс не останавливался, зависимости собраны, тесты запущены с `BuildProjectReferences=false`.

Release win-x64 опубликован через новый staging и синхронизирован с `C:\WWWROOT_CLAYZOR\Inventory` с сохранением logs/DataProtectionKeys. Release 5020: задача **`bash-12h1w50n`**, запуск PID задачи 99620, фактический exe PID **104228**. IIS пул `Clay_Inventory` запущен. Реальный Chrome на **5020 и 9080**: поиск «Москва» → 4 совпадения, 4 `(!)`, 4 `(отфильтровано)`, ошибок нет; очистка → 0 пометок и восстановленное обычное дерево. Снимки проверены.

Документация обновлена в `docs/clay-tree-view.md`, Tree `AGENTS.md` и разделе 45 основной инструкции. Beta ZIP: **2490 записей, 33,82 МБ (35 465 746 байт)**, SHA-256 **`D3FD57A463115D02ACE77FB15EA11C49411D05F80C5333B838AE0970AC80FCB6`**; обязательные файлы есть, logs/keys=0, не-Windows runtime=0. Нерешённых проблем по этому этапу нет. Изменения после `0497b8c`, включая быстрый поиск, не коммитировались; новый коммит только по отдельному указанию пользователя.


## Фиксация быстрого поиска и пометок ClayTreeView

Перед коммитом выполнен `git fetch --prune` в суперпроекте и трёх сабмодулях: чужих удалённых изменений нет, все ветки `main` синхронны. В `origin/main` отправлены Controls **`df0fce9`**, Inventory **`1166ac9`**, Tests **`e0f317f`**. Суперпроект фиксирует новые ссылки и данный handoff. Работа велась непосредственно в `main`, поэтому отдельный merge не требуется. Посторонние неотслеживаемые файлы в коммиты не включались.


## Исправление выбора документов DS_doc по отчёту внешнего агента

Источник: `promts/REMAINING_FORMS/2026-12-07/BETA_2026-12-07_07_DOCUMENT_LOOKUP.md` и одноимённый patch. До исправления Chrome на EquipmentForm id=5 воспроизвёл `Invalid object name 'Справочники.dbo.vwЛицаДокументов'` при открытии списка списания. Патч применён к Entities `SQLQueries.cs`: четыре DS_doc запроса используют `dbo.vwЛицаДокументов` в текущей базе `Документы`, без квалификации `[Справочники]`. Семантика фильтров не изменена. Добавлены `DocumentLookupSqlTests` (4 проверки), обновлены Entities `AGENTS.md` и `docs/agents/project.md`.

Проверки: профильные **4/4**, полный набор **2169 passed, 0 failed, 1 skipped, всего 2170**; Release win-x64 собран. Chrome 5020: списание/поступление с владельцем, поступление без владельца и оба бухгалтерских списка — без SQL-ошибок. Chrome IIS 9080: списание/поступление — без SQL-ошибок. Локальные условия возвращают пустые списки; выбор конкретного документа и автозаполнение поставщика в UI остаются для Beta с фактическими данными. Через linked server отдельно подтверждено чтение `vwЛицаДокументов` и поставщика проверочного документа. Записи в БД не выполнялись.

Release 5020: задача **`bash-hnbuosus`**, запуск PID 100732, фактический exe PID **50536**. IIS `Clay_Inventory` запущен. Beta ZIP: **2490 записей, 33,82 МБ (35 465 721 байт)**, SHA-256 **`58A7D7054C773A078B874AE7DC68C172A31677F5BF75A533B7E585271ADDE1E2`**; обязательные файлы есть, logs/keys=0, не-Windows runtime=0. Подробности — раздел 47 основной инструкции. Следующее действие после фиксации: Beta-приёмка выбора документа и поставщика на фактических данных. Изменения пока не коммитировались.


## Фиксация выбора документов DS_doc

Перед коммитом выполнен `git fetch --prune` в суперпроекте, Entities и Tests: чужих удалённых изменений нет. В `origin/main` отправлены Entities **`2bcde94`** «Исправить чтение лиц из базы Документы» и Tests **`5c8b56f`** «Проверить SQL выбора документов DS_doc». Суперпроект фиксирует новые ссылки, `docs/agents/project.md` и handoff. Работа велась непосредственно в `main`, отдельный merge не требуется. Внешний отчёт/patch и посторонние неотслеживаемые файлы в коммиты не включались.


## SIM, диалог отмены и отключённые черновики по свежим отчётам

Проверены комплекты `03-05_SIM_CANCEL` и `16_DRAFTS_DISABLED`. Тесты сначала применялись без производственных патчей: 3 падения SIM (`password` вместо `text`) и 1 падение Tel (Save не вызван при `ClayDraft:Enabled=false`). После применения всех четырёх производственных патчей эти проверки прошли **4/4**. Полный набор — **2170 passed, 0 failed, 1 skipped, всего 2171**.

Controls: `Sensitive` для текстовых секретов, стандартные кнопки общего диалога отмены, `ClayDraftRegistration.IsEnabled`. Inventory: текстовые PIN/PIN2/PUK/PUK2 без draft key, отдельные причины отказа сброса SIM, no-op ревизии только при выключенном черновике, отсутствие JS-хранилища и endpoint ключа при `false`. Документация обновлена в forms, Controls AGENTS и equipment-form.

Chrome SIM id=9: четыре `type=text`, enabled, `data-draft-exclude`, без draft key; диалог отмены содержит стандартные primary/error/reset кнопки. Локальные SIM-секреты пусты, поэтому непустые значения проверены только mock-тестами. IIS 9080 с `false`: script=0, автоматический key=0, ручной endpoint=404; Tel 1002 Save маркера подтверждён reload, затем исходное `CLAY_TEST` восстановлено вторым Save и reload. После `true`: script присутствует, key=200, ошибок нет. Deployed/source настройка оставлена `true`.

Release 5020: задача **`bash-ei5qkq71`**, запуск PID 12952, фактический exe PID **36788**. IIS запущен. Beta ZIP: **2490 записей, 33,82 МБ (35 466 700 байт)**, SHA-256 **`7EEECF76094E3CD35D6F795245A9FB349F99AA29E10631F856A0E8B090B73ADD`**; проверка обязательных файлов/runtime/logs/keys пройдена. Подробности — раздел 49 основной инструкции. Следующая Beta-приёмка: SIM с фактическими секретами и исходный сброс; пункт 16 — запись при `false` на Beta. Изменения пока не коммитировались.


## Фиксация SIM, диалога отмены и отключённых черновиков

Перед коммитом выполнен `git fetch --prune` в суперпроекте и трёх сабмодулях: чужих удалённых изменений нет. В `origin/main` отправлены Controls **`5a98c11`**, Inventory **`1e75007`**, Tests **`826f74a`**. Суперпроект фиксирует новые ссылки, `docs/agents/forms.md` и handoff. Работа велась непосредственно в `main`, отдельный merge не требуется. Отчёты/патчи внешнего агента и посторонние неотслеживаемые файлы в коммиты не включались.


## URI web.config и суперкомпактная плотность по новым отчётам

Применены комплекты `13-14_INVENTORY_CONFIG` (Web.Settings, Inventory, Tests) и `01-02-06-12_DENSITY` (Controls, Inventory, Tests). URI_* централизованно читаются из web.config по ContentRootPath, appsettings очищен от URI и повторного ClayTree:Dynamic. Добавлена ExtraCompact с сохранением через ClayDensity; общие CSS токены покрывают документ и диалоги. Простые Equipment-диалоги ограничены 600 px/окном, широкие исключения сохранены.

Первый браузерный прогон выявил обрезку даты/времени. По DOM extra-compact date 49/64 и time 33/52 (client/scroll). После централизованного изменения токенов на 176/164 и extra 160/152 во всех режимах clientWidth=scrollWidth; полные `18.11.2026` и `02:25:00` подтверждены снимками. Проверены 1920 и 375 px на 5020 и IIS 9080: Equipment, SIM, Tel, Net id=9, grid, tree; overflow=0, ошибок нет. Плотность возвращена comfortable.

Профильные тесты **30/30**. Первый полный набор содержал один transient сбой FinderTel stale candidate на коллекции bUnit; отдельно тест прошёл. Два следующих полных прогона (до и после коррекции ширины) — **2172 passed, 0 failed, 1 skipped, всего 2173**. Release win-x64 обновлён на 5020/IIS. Release 5020: задача **`bash-rtxu9mxo`**, запуск PID 65276, фактический exe PID **53820**; IIS запущен.

Обновлены Web.Settings/Controls/Tree AGENTS, project.md, equipment-form.md и раздел 51 основной инструкции. Beta ZIP: **2490 записей, 33,82 МБ (35 467 842 байта)**, SHA-256 **`2C04769FFFBDB18DED5ABB1461EB0F4AFC23EFD15455D83C59744220C9BC1E90`**; обязательные файлы есть, logs/keys=0, не-Windows runtime=0. Следующая Beta-приёмка: фактический web.config, пункты меню, состояние дерева и ширина остальных специализированных диалогов. Изменения пока не коммитировались.


## Фиксация URI web.config и суперкомпактной плотности

Перед коммитом выполнен `git fetch --prune` в суперпроекте и четырёх сабмодулях: чужих удалённых изменений нет. В `origin/main` отправлены Web.Settings **`8ac5677`**, Controls **`dca8ace`**, Inventory **`d4edb9c`**, Tests **`f8c4667`**. Суперпроект фиксирует новые ссылки, `docs/agents/project.md` и handoff. Работа велась непосредственно в `main`, отдельный merge не требуется. Отчёты/патчи внешнего агента и посторонние неотслеживаемые файлы не включались.


## Корпоративная культура по отчёту пункта 15

Применены все семь патчей `15_CORPORATE_CULTURE`: Web.Settings (ClayCorporateCulture + config + copy), Controls (формы/dynamic cells/print), Inventory/Users/MedicalTests Apply, Styles и ThemeStudio через суперпроект, новые тесты. Исходный/staging/deployed `Clayzor.Culture.config` совпадают по SHA-256. Схема БД и технические SQL/JSON/URL/UTC правила не менялись.

Проверки: новые тесты 2/2; полный набор **2174 passed, 0 failed, 1 skipped, всего 2175**. Решение и ThemeStudio собраны с 0 ошибок в отдельных output-каталогах, поскольку запущенные Styles/Users/MedicalTests блокировали обычный Debug. Временные output-каталоги удалены после первоначального NETSDK1152 при publish; чистый Release успешен. Chrome на 5020 и IIS: EquipmentForm id=9, dynamic grid и штатный HTML print без ошибок; print JS перехвачен, системный print/desktop Excel не запускались.

Release 5020: задача **`bash-wxue0ptm`**, запуск PID 90052, фактический exe PID **24276**. IIS запущен. Документация обновлена в Web.Settings AGENTS, project/forms/grid и разделе 53. Beta ZIP: **2491 запись, 33,83 МБ (35 472 554 байта)**, SHA-256 **`4DE70E71B6DB1F488F78DE84C973F82368D42EB63102ED83D4153AD9E332654D`**; обязательные файлы и culture config есть, logs/keys=0, не-Windows runtime=0. Следующее Beta-действие: сверка оставшихся специализированных форматтеров и настольный Excel. Изменения пока не коммитировались.


## Фиксация корпоративной культуры

Перед коммитом выполнен `git fetch --prune` в суперпроекте и шести сабмодулях: чужих удалённых изменений нет. В `origin/main` отправлены Web.Settings **`fc71df2`**, Controls **`3158af0`**, Inventory **`dadb69f`**, Users **`d50744b`**, MedicalTests **`a0673cc`**, Tests **`5c6882d`**. Суперпроект фиксирует ссылки, Styles, ThemeStudio, общие правила и handoff. Работа велась непосредственно в `main`, отдельный merge не требуется. Отчёт/патчи внешнего агента и посторонние файлы не включались.

## Beta 2026-12-08 — отчёты 1648 и 1744

На локальном IIS опубликована Release win-x64 из ab3dea6da58bb6a52e0eea4e83a17f41a9990657 ([PR #50](https://github.com/Postnn/Clayzor/pull/50)). Обновлялось только приложение Inventory на порту 9080. Конфигурация IIS и тестового пакета сохранена. Схема БД неизменна.

Архив C:\WWWROOT_CLAYZOR\Clayzor.Inventory.Beta.zip содержит 2487 записей в Inventory/, 35579639 байт. SHA-256: FAFAC8F36CF335DC7381DE0BA43834F3FA678F3C1F795B7974883622DCB29AC2. Сборка прошла, 2385/2385 тестов без браузера и 61/61 проверок IIS. На изолированной версии в Chrome проверен выбор двух дат в фильтре «Выдано» и выравнивание года. Оставшаяся визуальная приёмка передана пользователю на Beta. Подробности и откат — C:\WWWROOT_CLAYZOR\DEPLOYMENT.md.

## Beta Inventory — обязательность и даты

Выпущена сборка Release win-x64 из 1aaa11a0d4fcf363641dd867ad9c77a2415259ee ([PR #52](https://github.com/Postnn/Clayzor/pull/52)). IIS на 9080 обновлён, отдельный тестовый экземпляр на 5020 не перезапускался. В архиве 2487 записей, 35591088 байт. SHA-256 7E98192B466834624CBA96D817D9F04A738A1C41A42FD24119106B67F81E5B8E. Все 2419 небраузерных тестов и 61 проверка IIS прошли. Схема БД неизменна. Визуальная приёмка за пользователем. Подробности и откат — C:\WWWROOT_CLAYZOR\DEPLOYMENT.md.

## 14.12.2026 · единая схема публикации Clayzor

Подготовлены docs/Clayzor-Administrator.pdf и docs/Clayzor-Agents.md. В Users (база 13f9d87) изменены Kesco.App.Web.Users.csproj и web.config для OutOfProcess с передачей Windows-токена. Release win-x64 framework-dependent успешно опубликован во временный каталог, проверены DLL, hostingModel, forwardWindowsAuthToken, Windows Authentication и запрет анонимного доступа. При сборке есть предупреждения в зависимостях. Проверены рендер всех 8 страниц PDF, локальные ссылки и синтаксис PowerShell в Markdown. Рабочие приложения и IIS не переключались. Следующая проверка при развёртывании — реальный Windows-вход и SignalR на изолированном сайте. Общий загрузчик конфигурации, единый выпуск Styles и перевод стенда на общий пул описаны как целевая схема. Существующий /Inventory на 9080 занят приёмочным экземпляром.

Users опубликован в GitHub по команде владельца. Коммит 2903402, PR Users #3 слит в 032d0b9. Ссылка суперпроекта fb27134, PR Clayzor #63 слит в be257e7. Проверено дерево origin/main и чистое состояние Users. Рабочее дерево суперпроекта с локальными изменениями Locations не переключалось. Развёртывание IIS остаётся отдельным этапом.

Проверена интеграция Locations на 281121a. Восемь файлов из предыдущей сверки вошли в dcbf5f6, Controls закреплён на 3b04c9f. Ссылки всех 11 сабмодулей совпали с индексом суперпроекта. Для дальнейшей миграции использовать актуальный main с двумя руководствами в docs.

## 14.12.2026 · единая публикация r02

Рабочая копия C:\CLAYZOR-KIMI\Clayzor-platform-iis создана от aea57b1 с закреплёнными ревизиями. Изменения локальные. Web.Settings загружает конфигурацию среды и культуру, Controls формирует карту импортов и подключения статики. Во всех трёх проектах заменены загрузка параметров и App.razor. Locations использует URI_styles для иконок. Локальный Styles поддерживает CORS для трёх портов. В build добавлены New-ClayEnvironment, New-ClayIisSite, Publish-ClayRelease, Install-ClayRelease и Test-ClayIis. Обновлены два руководства в docs, копии также помещены в основную папку docs.

Сайт и пул ClayzorPlatform, http://localhost:9081, привязки 127.0.0.1 и ::1. Выпуск r02, C:\WWWROOT_CLAYZOR\Platform\Packages\r02.sha256. Предыдущий r01 сохранён. IIS 9080 продолжает работать отдельно. C:\CLAYZOR_CONFIG\IIS-9081 содержит общие Connections.config, URI.config, Settings.config, Clayzor.Culture.config и styles.active. DS_user на localhost, DS_resource, DS_person и DS_doc на OTR-AGENT. Выполнен SELECT DB_NAME() из административного сеанса по всем четырём подключениям.

Release win-x64 framework-dependent. 2612/2612 тестов с фильтром FullyQualifiedName!~Browser, в том числе два новых ClayDeploymentTests. Сборка Styles успешна. При публикации зарегистрированы предупреждения NU1903 для ImageSharp и System.Security.Cryptography.Pkcs. В IIS проверены SHA-256 трёх DLL, 401 без входа, 7 авторизованных маршрутов, 44 ресурса и согласование SignalR, 5 адресов из общего URI.config. При первом параллельном старте r01 один ответ 503 Inventory, повтор и проверка r02 успешны. Переключение и откат Users и Styles r02 → r01 → r02 проверены. Для ручной проверки остались интерактивная работа, права пользователя, переходы из интерфейса и старые вкладки при обновлении. Chrome не запускался.

15 неиспользуемых каталогов после проверки резервных ZIP вынесены из C:\CLAYZOR-KIMI в %LOCALAPPDATA%\Clayzor\WorktreeBackup-20261214. Массовое удаление отклонено автоматической проверкой, место на диске не освобождено. Следующий шаг — ручная приёмка и по команде владельца интеграция сабмодулей и суперпроекта.

## 15.12.2026 · единственный сайт Clayzor на 9081

Настройки IIS сохранены в Clayzor-before-consolidation-20261215. Старый сайт на 9080 и три пула Clay_Inventory, Clay_Inventory_Acceptance, Clay_Locations удалены. Сайт ID 3 переименован в Clayzor, общий пул ClayzorPlatform. Все три приложения и Styles работают на r02. Пять старых каталогов публикации, четыре каталога r01 и пять старых архивов отправлены в корзину Windows. Восстановление r01 потребует вернуть соответствующий пакет. Для текущей версии сохранены четыре архива и r02.sha256. Проверка после переименования прошла по семи маршрутам, 44 ресурсам и согласованию SignalR.

Слиты Web.Settings #2 80d8cd3, Controls #19 5643901, Inventory #58 9ab8dd7, Locations #2 15d1317, Users #4 7b6e055, Tests #60 573b0f3. Суперпроект включает пять скриптов, CORS локального Styles и обновлённые руководства. Дальше требуется интерактивная приёмка владельцем.

## 15.12.2026 · плоские каталоги платформы, r03

На сайте Clayzor (9081, пул ClayzorPlatform) физические пути IIS изменены на C:\WWWROOT_CLAYZOR\Platform\apps\Inventory, apps\Locations и apps\Users. Настройки находятся в Platform\configs, переменная CLAYZOR_CONFIG и адрес styles.active обновлены. Ключи Data Protection расположены в keys по приложению. В www\Styles\Clayzor лежат css и js. В C:\ClayzorPackages сохранены четыре ZIP r03 и контрольные суммы. Старые ZIP и прежний каталог версий удалены с сервера через корзину.

Изменены Controls/Assets, три App.razor, ClayDeploymentTests, Publish-ClayRelease, Install-ClayRelease, Test-ClayIis и оба руководства. Установщик заменяет каталог приложения по постоянному пути и файлы Styles по отдельности. Повторная публикация Styles проверена после блокировки переименования корня статики IIS. Включая динамические импорты, метка кеша передаётся параметром v. Тесты Release без Browser — 2612/2612. На IIS проверены 7 маршрутов, 44 ресурса, согласование SignalR, хеши DLL и файлов Styles. По HTTP configs и keys вернули 404. Интерактивная проверка владельцем. Изменения после b8214b8 в локальной рабочей копии без коммита.

## 15.12.2026 · единый каталог сторонних библиотек

Сайт Clayzor, общий пул ClayzorPlatform, адрес http://localhost:9081. Все приложения r04, Styles r03, 2273 файла в www\Styles\Libraries. Сверены SHA-256 трёх DLL, состав архивов, хеш комплекта и все три ClayLibraries.sha256. В C:\ClayzorPackages остались активные пакеты и r04.sha256. Изменены Controls/Assets, App.razor и Program.cs трёх приложений, ClayDeploymentTests, ClayLibraries.ps1 и сценарии публикации, установки и проверки, оба руководства. Изменения локальные.

2613/2613 тестов Release с исключением Browser. В IIS проверены 7 маршрутов, 48 ресурсов, согласование SignalR, импорты CSS, шрифт и модуль PDF.js. Отказ при несовпадении суммы проверен. При переустановке Inventory обнаружена блокировка корня IIS, исправлена заменой содержимого с восстановлением при ошибке. Проверено повторное обновление. WAS 5078 подтверждает возможный перезапуск общего пула даже при поставке одного приложения. После обновления все три приложения отвечают. Ручная проверка интерактивного UI остаётся за владельцем.

## 15.12.2026 · библиотеки перенесены в www\Styles\Clayzor\Libraries

На IIS Clayzor установлены Users, Inventory и Locations r05, Styles r03. Обновлены ClayAssetPath, ClayDeploymentTests, ClayLibraries.ps1, Install-ClayRelease.ps1, Test-ClayIis.ps1 и оба руководства. Проверены хеши комплекта из 2273 файлов, основных DLL и Controls трёх приложений. Предыдущий каталог Styles\Libraries и пакеты приложений r04 убраны в корзину. После удаления старого пути проверены 7 маршрутов, 48 ресурсов, согласование SignalR, PDF-модуль, шрифт и импорты _content. Старый адрес возвращает 404. 2613/2613 тестов Release без Browser. Изменения локальные. Для открытых до переноса вкладок выполнить F5.

## 15.12.2026 · интеграция плоской структуры IIS и Libraries

Слиты Controls #20 be145d2, Inventory #59 8bbb249, Locations #3 e4d1d67, Users #5 441b6eb, Tests #61 e9cdb5c. Web.Settings уже закреплён на 80d8cd3. Перед интеграцией суперпроекта повторно проверены 7 маршрутов и 48 ресурсов на 9081, согласование SignalR. В docs/agents/project.md обновлены правила сборки, подключения ресурсов и настроек. Состояние стенда — приложения r05 и Styles r03. При возобновлении работы получить main и выполнить git submodule update --init --recursive в чистой рабочей копии. Интерактивную проверку проводит владелец.

## 16.12.2026 — единый MudBlazor 9.16.0
Directory.Build.targets фиксирует точный [9.16.0] для всех ссылок MudBlazor. Сборка из отдельного каталога на основе fea726d с текущими правками Locations, общих компонентов и тестов, без незавершённой миграции Resources. Release решения 0 ошибок, 163 предупреждения. Вне браузера 2682/2682. В рабочем каталоге выполнен restore.
Пакеты C:\ClayzorPackages\{Inventory,Locations,Users}-mud916.zip и Libraries-F3A23D6741A2D32EF351960A39A88E7061163FE842B15486D00C02490AC45CC0.zip. За одну остановку ClayzorPlatform обновлены все три приложения и MudBlazor в Libraries. Резервную копию не создавали. Test-ClayIis: семь маршрутов HTTP 200, 49 ресурсов, SignalR для трёх приложений. SHA-256 CSS и JS по URL каждой страницы соответствует NuGet 9.16.0. IIS PID Inventory 15068, Locations 11968, Users 12548. Локальные процессы разработки не перезапускались. При следующем обновлении пересобрать все пакеты и сверить манифесты Libraries до остановки пула.
