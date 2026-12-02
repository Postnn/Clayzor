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
