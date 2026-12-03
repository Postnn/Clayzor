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
