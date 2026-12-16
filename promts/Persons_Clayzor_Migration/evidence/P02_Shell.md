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

- P02-A — PASS. Пакет `Persons-20261216-120840-595.zip` (SHA-256 `FDCD81654B3AA4FBADC336489E40AE5549341A9A721395CBD6935B1D58ED31E5`) установлен в `Clayzor/Persons`. `Test-ClayIis` подтвердил оба маршрута, 60 ресурсов и SignalR пяти приложений со Styles `20261216-return`. Anonymous `/Persons/Search` вернул 401. Авторизованный Chrome подтвердил base `/Persons/`, один h1, общую панель и отсутствие MudAlert и clayDraftStore.
- P02-B не получает PASS до проверки двумя разными Windows-пользователями и reconnect. Проверены изоляция по регистрации сервисов и один авторизованный контекст.
- После слияния с актуальным main Release-сборка прошла с 0 ошибок, профильные тесты — 2745 passed. Merge `46872b1454d14041a80cc79d5620719638a02a2e` отправлен в `Postnn/Clayzor/main`.
- Прежних архивов `Persons-*.zip` не было; удалено 0. Текущий пакет сохранён в `C:\ClayzorPackages` для отката.
- Для P01 исходная Release-сборка в `C:\CLAYZOR-KIMI\Clayzor` была заблокирована DLL чужих запущенных приложений. Отдельный worktree устранил блокировку; чужие процессы не останавливались.

Следующий шаг по оркестратору: P42 — фактические общие скрипты Persons и разграничение подтверждённых и неподтверждённых обработчиков.
