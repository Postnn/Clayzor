# Сборка, конфигурация и карта проекта

Команды и пути в примерах приведены от корня суперпроекта.

## Build & Run
```
dotnet build Clayzor.sln
dotnet run --project src\Clayzor.App.Web.MedicalTests
```
Dev URL: `http://localhost:5010`

## Tests
```
dotnet test tests\Clayzor.Lib.Web.Controls.Tests
```
Тестовый проект: xUnit, `net10.0`. Покрывает SQL-билдер, модель фильтра, JSON/URL-сериализацию, описание и индикатор. См. `tests/Clayzor.Lib.Web.Controls.Tests/`.

Watch with hot reload (VS Code task also available):
```
dotnet watch run --project src\Clayzor.App.Web.MedicalTests
```

## Project dependency chain
```
Clayzor.Lib.DALC          ← Dapper, SqlClient
Clayzor.Lib.Entities       ← DALC + Dapper (column mapping)
Clayzor.Lib.Web.Settings   ← config bindings (no DB dep)
Clayzor.Lib.Web.Controls ← Entities + Web.Settings + MudBlazor (Razor Class Library)
Clayzor.App.Web.MedicalTests ← all of the above (web app entry point)
Clayzor.Lib.Web.Menu.Queries ← Entities + Web.Settings + Controls (общее меню Inventory/Locations)
Kesco.App.Web.Inventory ← Controls + DBSelect + Menu.Queries
Kesco.App.Web.Locations ← Controls + DBSelect + Menu.Queries (dev URL http://localhost:5021)
```

## Configuration — connection string priority

`BindClaySettings()` in `Clayzor.Lib.Web.Settings/ClayAppSettings.cs`:
1. Биндит секцию `ClayApp` из конфигурации (`appsettings.json` + `web.config`)
2. Если `ConnectionString` пуста — читает имя из `ClayGrid:Dynamic:ConnectionStringName` (по умолчанию `"DefaultConnection"`)
3. Читает строку подключения с этим именем из `web.config` через `System.Configuration.ConfigurationManager.OpenMappedExeConfiguration().ConnectionStrings`
4. `URI_help_clayGrid` читается из `web.config` через `ConfigurationManager.AppSettings` (ключ `URI_help_clayGrid`)
5. `DictionaryConnectionString` — аналогично п.3 с именем `"DictionaryConnection"`
6. Inventory дополнительно вызывает `AddWebConfigUriSettings` с `web.config` от `ContentRootPath`: все `URI_*` из `appSettings` становятся корневыми ключами `IConfiguration`; ручное перечисление URI в `Program.cs` и дублирование в `appsettings.json` не требуются

Оба `appsettings.json` и `web.config` участвуют в конфигурации; `web.config` — основной источник для `connectionStrings` и `appSettings`. Локальные переопределения — в `appsettings.Development.json` (gitignored).

Общий `src/Clayzor.Lib.Web.Settings/Clayzor.Culture.config` задаёт корпоративные числа, проценты, валюту и даты. Inventory, Users, MedicalTests, Styles и ThemeStudio вызывают `ClayCorporateCulture.Apply()` при старте. Файл обязан попадать в output/publish каждого приложения. Это настройка отображения, а не технических форматов SQL, JSON, URL или разборов фильтров.

`ClayDraft:Enabled` в `appSettings` web.config глобально включает/отключает клиентский черновик. `BindClayDraftSettings()` читает ключ через `ConfigurationManager`; по умолчанию `true`. При `false` общий сервис не вызывает JS/IndexedDB/HTTP-ключ, возвращает здоровые пустые no-op регистрации и не удаляет старые черновики. После изменения требуется перезапуск приложения.

### Inventory: раздельные SQL Server

Inventory использует `DS_user` для `Инвентаризация`, `DS_resource` и `DS_person` для `Справочники`, `DS_doc` для `Документы`. Это независимые строки подключения: на стенде базы справочников и документов могут находиться на другом SQL Server и использовать SQL-аутентификацию, тогда как `DS_user` сохраняет Windows Integrated Auth.

Распределённые batch, выполняемые через `DS_user`, обозначают серверы как `{0}.[Справочники]` и `{1}.[Документы]`. Перед выполнением вызывается `DbManager.FormatDistributedQuery`. `Program.cs` заполняет источники из `Data Source` строк `DS_resource` и `DS_doc` через `SqlConnectionStringBuilder`; квадратные скобки и escaping выполняются централизованно. На SQL Server, обслуживающем `DS_user`, связанный сервер должен называться точно так же, как соответствующий `Data Source`. Запросы, уже выполняемые через `DS_person`/`DS_doc` на целевом сервере, не используют linked server и не проходят это форматирование. В частности, все четыре запроса DS_doc к связям документов с лицами используют `dbo.vwЛицаДокументов` в текущей базе `Документы`, без `[Справочники]`.

`Program.cs` registers MudBlazor and MudBlazor.Extensions:
```csharp
builder.Services.AddMudServices();
builder.Services.AddMudExtensions(cfg => cfg.WithDefaultDialogOptions(d => d.DragMode = MudDialogDragMode.Simple));
```

`App.razor` must include MudBlazor.Extensions CSS and JS:
```html
<link href="_content/MudBlazor.Extensions/mudBlazorExtensions.min.css" rel="stylesheet" />
<script src="_content/MudBlazor.Extensions/js/mudBlazorExtensions.js"></script>
```

`App.razor` must also include Clayzor RCL JS scripts:
```html
<script src="_content/Clayzor/js/clayColumnSettings.js"></script>
<script src="_content/Clayzor/js/clayGridColumnDrag.js"></script>
<script src="_content/Clayzor/js/clayGridPrint.js"></script>
<script src="_content/Clayzor/js/clayGridExcel.js"></script>
<script src="_content/Clayzor/js/clayFormWindow.js"></script>
<script src="_content/Clayzor/js/clayDraftStore.js"></script>
<script src="_content/Clayzor/js/clayDensity.js"></script>
```

- `appsettings.Development.json` is gitignored — use it for local connection strings
- `Program.cs` регистрирует `ClayErrorService` как Scoped и как `ISqlErrorHandler`, передаёт `ISqlErrorHandler` в конструктор `DbManager`

## Map / где что искать

| Что | Где |
|---|---|
| Доступ к БД, SQL-конвенции, пагинация SQL Server 2008 R2 | **[src/Clayzor.Lib.DALC/AGENTS.md](../../src/Clayzor.Lib.DALC/AGENTS.md)** |
| Entity CRUD & Lookup, добавление новых сущностей | **[src/Clayzor.Lib.Entities/AGENTS.md](../../src/Clayzor.Lib.Entities/AGENTS.md)** |
| Документация по Entity, CRUD, ILookupEntity | [src/Clayzor.Lib.Entities/docs/entity-crud.md](../../src/Clayzor.Lib.Entities/docs/entity-crud.md) |
| Воркфлоу добавления новой сущности | [src/Clayzor.Lib.Entities/docs/adding-new-entity.md](../../src/Clayzor.Lib.Entities/docs/adding-new-entity.md) |
| Роль сборки настроек/конфигурации | **[src/Clayzor.Lib.Web.Settings/AGENTS.md](../../src/Clayzor.Lib.Web.Settings/AGENTS.md)** |
| Правила форм и Services Inventory | **[src/Kesco.App.Web.Inventory/AGENTS.md](../../src/Kesco.App.Web.Inventory/AGENTS.md)** |
| Правила Locations и порт 5021 | **[src/Kesco.App.Web.Locations/AGENTS.md](../../src/Kesco.App.Web.Locations/AGENTS.md)** |
| Общее меню Inventory/Locations и справка по URL | **[src/Clayzor.Lib.Web.Menu.Queries/AGENTS.md](../../src/Clayzor.Lib.Web.Menu.Queries/AGENTS.md)** |
| Shared-компоненты (ClayGrid, ClayComboBox, ClayEditForm, ...), интерфейсы, сервисы, серверная группировка, фильтрация, фильтр-трей, сериализация, локализация | **[src/Clayzor.Lib.Web.Controls/AGENTS.md](../../src/Clayzor.Lib.Web.Controls/AGENTS.md)** |
| Документация ClayGrid | [src/Clayzor.Lib.Web.Controls/docs/clay-grid.md](../../src/Clayzor.Lib.Web.Controls/docs/clay-grid.md) |
| Документация ClayComboBox | [src/Clayzor.Lib.Web.Controls/docs/clay-combo-box.md](../../src/Clayzor.Lib.Web.Controls/docs/clay-combo-box.md) |
| Документация ClayEditForm | [src/Clayzor.Lib.Web.Controls/docs/clay-edit-form.md](../../src/Clayzor.Lib.Web.Controls/docs/clay-edit-form.md) |
| Документация ClayErrorBar | [src/Clayzor.Lib.Web.Controls/docs/clay-error-bar.md](../../src/Clayzor.Lib.Web.Controls/docs/clay-error-bar.md) |
| Документация ClayColumnFilterDialog | [src/Clayzor.Lib.Web.Controls/docs/clay-column-filter-dialog.md](../../src/Clayzor.Lib.Web.Controls/docs/clay-column-filter-dialog.md) |
| Документация ConfirmDialog | [src/Clayzor.Lib.Web.Controls/docs/confirm-dialog.md](../../src/Clayzor.Lib.Web.Controls/docs/confirm-dialog.md) |
| Форма телефонного номера Tel и руководство пользователя | [src/Kesco.App.Web.Inventory/docs/phone-form.md](../../src/Kesco.App.Web.Inventory/docs/phone-form.md) |
| Подтверждённые пропуски EquipmentForm_2 | [promts/EquipmentForm_2_skipped.md](../../promts/EquipmentForm_2_skipped.md) |
| Руководство пользователя ModelEquipmentForm | [src/Kesco.App.Web.Inventory/docs/model-equipment-form.md](../../src/Kesco.App.Web.Inventory/docs/model-equipment-form.md) |
| Руководство пользователя EquipmentIns | [src/Kesco.App.Web.Inventory/docs/equipment-ins.md](../../src/Kesco.App.Web.Inventory/docs/equipment-ins.md) |
| Руководство пользователя EquipmentForm | [src/Kesco.App.Web.Inventory/docs/equipment-form.md](../../src/Kesco.App.Web.Inventory/docs/equipment-form.md) |
| Контракты EquipmentForm | [src/Kesco.App.Web.Inventory/docs/equipment-form-write-contracts.md](../../src/Kesco.App.Web.Inventory/docs/equipment-form-write-contracts.md) |
| Руководство пользователя ClaySelect | [src/Clayzor.Lib.Web.Controls/docs/clay-select-user-guide.md](../../src/Clayzor.Lib.Web.Controls/docs/clay-select-user-guide.md) |
| Динамический режим ClayGrid — план реализации (G0–G14, выполнены) | [src/Clayzor.Lib.Web.Controls/Components/Grid/promts/_done/DynamicFilter/_readme_grid_dynamic.md](../../src/Clayzor.Lib.Web.Controls/Components/Grid/promts/_done/DynamicFilter/_readme_grid_dynamic.md) |
| Динамический режим ClayGrid — багфиксы (GF1–GF16) | [src/Clayzor.Lib.Web.Controls/Components/Grid/promts/_done/DynamicFilter/GF0_README_dynamic_fixes.md](../../src/Clayzor.Lib.Web.Controls/Components/Grid/promts/_done/DynamicFilter/GF0_README_dynamic_fixes.md) |
| Динамический режим ClayGrid — группировка (GG1–GG9) | [src/Clayzor.Lib.Web.Controls/Components/Grid/promts/_done/GG/GG0_README_dynamic_grouping.md](../../src/Clayzor.Lib.Web.Controls/Components/Grid/promts/_done/GG/GG0_README_dynamic_grouping.md) |
| Динамический режим ClayGrid — снятие потолка уровней (GN1–GN4) | [src/Clayzor.Lib.Web.Controls/Components/Grid/promts/_done/GN/GN0_README_grouping_levels.md](../../src/Clayzor.Lib.Web.Controls/Components/Grid/promts/_done/GN/GN0_README_grouping_levels.md) |
| Динамический режим ClayGrid — печать и Excel (GE1–GE6) | [src/Clayzor.Lib.Web.Controls/Components/Grid/promts/_done/GE/GE0_README_dynamic_export.md](../../src/Clayzor.Lib.Web.Controls/Components/Grid/promts/_done/GE/GE0_README_dynamic_export.md) |
| ClayGrid — багфиксы UX (GB1–GB11) | [src/Clayzor.Lib.Web.Controls/Components/Grid/promts/_done/DynamicFilter/GB0_README_grid_ux_fixes.md](../../src/Clayzor.Lib.Web.Controls/Components/Grid/promts/_done/DynamicFilter/GB0_README_grid_ux_fixes.md) |
| DynamicGrid: SQL-схема (dev/test стенд) | [scripts/dynamic-grid/schema.sql](../../scripts/dynamic-grid/schema.sql) |
| DynamicGrid: быстрый поиск (QS0–QS9) | [src/Clayzor.Lib.Web.Controls/Components/Grid/promts/_done/QS/QS0_README_quick_search.md](../../src/Clayzor.Lib.Web.Controls/Components/Grid/promts/_done/QS/QS0_README_quick_search.md) |
| ClayGrid — аудит безопасности (GA0–GA9, GA1–GA6 выполнены) | [src/Clayzor.Lib.Web.Controls/Components/Grid/promts/GA0_README_audit_grid.md](../../src/Clayzor.Lib.Web.Controls/Components/Grid/promts/GA0_README_audit_grid.md) |
| Типографика, шрифты, style enforcement (Variant A, build-time, checklist) | **[src/Clayzor.App.Web.MedicalTests/AGENTS.md](../../src/Clayzor.App.Web.MedicalTests/AGENTS.md)** |
| Закон стиля (исходник) | [STYLE_RULES.md](../../STYLE_RULES.md) |
| Промты внедрения стиля (выполнены) | [promts/_done/STYLE_PROMPTS.md](../../promts/_done/STYLE_PROMPTS.md) |
