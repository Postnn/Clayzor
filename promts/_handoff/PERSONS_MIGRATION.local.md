# Persons · миграция на Clayzor

Состояние на 16.12.2026: P01 и P02 — IMPLEMENTED; следующий шаг P42 — ACTIVE. PASS не присвоен из-за стендовых проверок.

## Среда

- Рабочее дерево: `C:\CLAYZOR-KIMI\Clayzor-Persons`, ветка `persons-migration`.
- Базовый SHA суперпроекта: `1ee21d650db50645f880815e1efc70482461ef49`.
- Legacy Persons: `20eb6b4fe7a410a3ae3350967151f177886db2a7`.
- Сабмодули инициализированы на закрепённых ревизиях и не изменялись.
- Основное дерево `C:\CLAYZOR-KIMI\Clayzor` оставлено другим агентам. Созданные ранее файлы `promts/Persons_Clayzor_Migration` перенесены в новое дерево; ZIP скопирован в `BETA/`.
- Схема БД не изменялась. Remote для отдельного модуля Persons не задан, gitlink не создан; приложение зафиксировано в суперпроекте.
- Feature commit `8a52066`, merge commit `46872b1454d14041a80cc79d5620719638a02a2e`; ветка и merge отправлены в GitHub, IIS-публикация выполнена.

## Реализация P02

- Новый `src/Kesco.App.Web.Persons`: .NET 10 Blazor Interactive Server, Negotiate, fallback authorization, MudBlazor, общие Clay-ресурсы.
- `Program.cs`: DS_person основной; scoped/keyed DS_user, DS_person, DS_doc, DS_Buh; ClayErrorService, окна, тема, плотность, presence; Employee/DbManager без singleton-состояния.
- `Components/Pages/Home.razor`: `/`, `/Search`, `/Search.aspx`, один заголовок «Справочник лиц», серверное получение CurrentUser через DS_user.
- `Components/App.razor`: base href из Request.PathBase. Черновики выключены в `web.config` (`ClayDraft:Enabled=false`).
- `Properties/launchSettings.json`: `http://localhost:5024`.
- `Clayzor.sln`: проект добавлен в `src`.
- `build/Publish-ClayRelease.ps1`, `Install-ClayRelease.ps1`, `Test-ClayIis.ps1`: добавлен Persons и его маршруты.
- Реестры: `promts/Persons_Clayzor_Migration/Progress.csv`, `Checks.csv`, `Interfaces.csv`.
- Доказательства: `evidence/P01_Baseline.md`, `evidence/P02_Shell.md`.

## Проверки

- `dotnet build src/Kesco.App.Web.Persons/Kesco.App.Web.Persons.csproj -c Release --nologo` — 0 ошибок.
- `dotnet build Clayzor.sln -c Debug --nologo -v:minimal` — 0 ошибок.
- `dotnet build Clayzor.sln -c Release --nologo -v:minimal` — 0 ошибок, 262 существующих предупреждения.
- `dotnet test tests/Clayzor.Lib.Web.Controls.Tests/Clayzor.Lib.Web.Controls.Tests.csproj -c Release --no-build --filter 'FullyQualifiedName!~Browser' --nologo` — 2738 passed, 0 failed, 0 skipped.
- Publish win-x64 успешен; web.config: OutOfProcess, forwardWindowsAuthToken=true, Windows Auth=true, anonymous=false, inheritInChildApplications=false.
- Три PowerShell-скрипта прошли синтаксический разбор.
- Anonymous `/Search`: 401 Negotiate.
- Авторизованный Chrome: `/`, `/Search`, `/Search.aspx` — один h1 и общая панель, ошибок нет; 360 px без горизонтального переполнения. Финальный `/Search`: h1=1, панель=1, MudAlert=0, clayDraftStore=0.
- Временные Chrome-профили и publish-артефакты удалены.

## Запущено

- Development Persons на 5024 остановлен перед выпуском.
- IIS Persons: `http://localhost:9081/Persons/Search`, пакет `Persons-20261216-120840-595.zip`.
- Chrome CDP другого рабочего окружения на 9222 использовался только для открытия и закрытия проверочных вкладок; процесс не изменялся.
- Чужие Inventory, Locations, Users, Resources не останавливались.

## Нерешённое и следующее действие

- P02-A: PASS. Установлен пакет `Persons-20261216-120840-595.zip`; `Test-ClayIis` проверил оба маршрута, 60 ресурсов и SignalR пяти приложений. Merge `46872b1454d14041a80cc79d5620719638a02a2e` находится в удалённом main. После слияния Release 0 ошибок, 2745 тестов passed. Прежних архивов Persons не было, текущий сохранён для отката.
- P02-B: проверить двумя Windows-пользователями и reconnect.
- P01: нужны синтетические ID сотрудника с лицом/без лица и рабочий legacy для версий скриптов. Python и Node.js отсутствуют, поэтому verify.py и replay.cjs не запускались.
- Следующий шаг: P42 по `promts/Persons_Clayzor_Migration/tasks/P42.md`; прочитать `04_Client_Review.md`, зафиксировать подтверждённые кодом и неподтверждённые стендом обработчики. Затем P03.
