# P02 · Каркас приложения Persons

Дата: 16.12.2026. Рабочее дерево: `C:\CLAYZOR-KIMI\Clayzor-Persons`, ветка `persons-migration`.

## Реализация

- Создан `src/Kesco.App.Web.Persons` на .NET 10, Blazor Interactive Server, MudBlazor 9 и Negotiate. MVC, System.Web, BLToolkit и RazorGenerator не подключались.
- Проект добавлен в `Clayzor.sln` в папку `src`. Remote и gitlink не создавались: согласованный адрес репозитория отсутствует.
- Development URL: `http://localhost:5024`; маршруты `/`, `/Search`, `/Search.aspx`.
- `Program.cs` использует `AddClayDeployment`, `UseClayStaticFiles`, `DapperColumnMapper`, fallback authorization policy, `ClayErrorService`, `ClayErrorBar`, общие окна, тему, плотность и presence.
- Основной контекст — `DS_person`; отдельные scoped/keyed контексты — `DS_user`, `DS_person`, `DS_doc`, `DS_Buh`. Подстановки основного соединения вместо именованного нет.
- Текущий `Employee` и `DbManager` принадлежат circuit/page scope. Мутабельного пользовательского состояния в singleton нет.
- `ClayDraft:Enabled=false`; endpoint ключа и клиентский модуль черновиков подключаются только при включённой настройке.
- `App.razor` формирует base href из `Request.PathBase`; `web.config` использует OutOfProcess, Windows Authentication, запрет anonymous и `inheritInChildApplications=false`.
- `build/Publish-ClayRelease.ps1`, `Install-ClayRelease.ps1` и `Test-ClayIis.ps1` принимают Persons; IIS-проверка включает оба адреса поиска.

## Фактические проверки

- `dotnet build src/Kesco.App.Web.Persons/Kesco.App.Web.Persons.csproj -c Release --nologo`: успешно, 0 ошибок.
- `dotnet build Clayzor.sln -c Debug --nologo -v:minimal`: успешно, 0 ошибок.
- `dotnet build Clayzor.sln -c Release --nologo -v:minimal`: успешно, 0 ошибок; 262 предупреждения существующих проектов и NuGet.
- `dotnet test tests/Clayzor.Lib.Web.Controls.Tests/Clayzor.Lib.Web.Controls.Tests.csproj -c Release --no-build --filter 'FullyQualifiedName!~Browser' --nologo`: 2738 passed, 0 failed, 0 skipped.
- `dotnet publish src/Kesco.App.Web.Persons/Kesco.App.Web.Persons.csproj -c Release -r win-x64 --self-contained false ...`: успешно. В опубликованном web.config подтверждены `OutOfProcess`, `forwardWindowsAuthToken=true`, `Kesco.App.Web.Persons.dll`, Windows Auth и запрет anonymous.
- Синтаксис трёх изменённых PowerShell-скриптов проверен парсером PowerShell.
- HTTP `/Search` без аутентификации: 401 с `WWW-Authenticate: Negotiate`.
- Авторизованный Chrome: `/Search` имеет title и один `h1` «Справочник лиц», одну общую панель действий и ноль MudAlert.
- `/` и `/Search.aspx` в авторизованном Chrome при ширине 360 px: один заголовок и общая панель, `clientWidth=360`, `scrollWidth=360`, ноль MudAlert.

## Ограничения

- P02-A не получает PASS до запуска под виртуальным каталогом `/Persons` на IIS. Установка и изменение общего пула не выполнялись.
- P02-B не получает PASS до проверки двумя разными Windows-пользователями и reconnect. Проверены изоляция по регистрации сервисов и один авторизованный контекст.
- Для P01 исходная Release-сборка в `C:\CLAYZOR-KIMI\Clayzor` была заблокирована DLL чужих запущенных приложений. Отдельный worktree устранил блокировку; чужие процессы не останавливались.

Следующий шаг по оркестратору: P42 — фактические общие скрипты Persons и разграничение подтверждённых и неподтверждённых обработчиков.
