# L01 — каркас Kesco.App.Web.Locations

## Задача

Создать `src/Kesco.App.Web.Locations` по актуальному Inventory, без зависимости приложения от Inventory. Подключить существующие DALC, Entities, Settings, Controls и DBSelect. Добавить проект в `Clayzor.sln`.

## Обязательное содержимое

- `net10.0`, MudBlazor 9.x, Negotiate 10.x, Interactive Server;
- `Properties/launchSettings.json`: только `http://localhost:5021`;
- `Program.cs`: corporate culture, web.config, ClayGrid/Tree, scoped DbManager с `ISqlErrorHandler`, Windows impersonation текущего пользователя, тема/плотность Inventory, auth, DataProtection, antiforgery;
- `App.razor`: те же общие CSS/JS, что у Inventory, включая tree, grid, select, form window, timezone и draft по настройке;
- `MainLayout`: `ClayThemeHost`, providers, `ClayErrorBar`, reconnect и общие действия формы;
- `web.config`: `AppName=Расположения`, `DS_user`, Windows auth, OutOfProcess, `Sql:UseWindowsImpersonation=true`, URI связанных форм и wiki;
- локальные AGENTS и `.gitignore` для bin/obj, DataProtectionKeys, logs и Development-overrides;
- домашняя страница перенаправляет на `/Locations/Search`; alias `/Locations/Search.aspx` обязателен.

Не создавать второй Employees, Repository, CRUD-service или локальные копии Clay-компонентов. Не копировать секреты чужих connection strings: Locations использует DS_user; дополнительные строки добавляются только вместе с реальной потребностью.

## Проверка

1. `dotnet build src/Kesco.App.Web.Locations/Kesco.App.Web.Locations.csproj` — 0 ошибок.
2. Порт 5021 свободен до запуска; после запуска HTTP 200 на `/Locations/Search`.
3. Ctrl+F5 не показывает базовую тему/оранжевый индикатор перед выбранной темой.
4. SQL exception в smoke-сценарии содержит полный утверждённый контекст.
5. Обновить `promts/_handoff/LOCATIONS.md`.
