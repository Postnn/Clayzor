# L05 — интеграция, picker return и приёмка

## Главное меню

- Inventory `URI_location_search=http://localhost:5021/Locations/Search` включает существующий пункт 1010; Beta URI задаётся отдельно при публикации.
- Locations должен показывать то же главное меню без ProjectReference на Inventory. Использовать отдельную сборку `Clayzor.Lib.Web.Menu.Queries`, зависящую от Controls/Entities/Settings, как legacy `Kesco.Lib.Web.Menu.Inventory.V4`; не копировать классы меню и не размещать их в Controls.
- Проверить вложенный IIS PathBase, абсолютные/относительные URI, disabled reasons и отсутствие `window.open`.

## Picker return

Реализовать server-validated контракт вызова из общего `ClaySelectAdvancedSearchService` для расположения и розетки. Сохранить `return`, `socket`, `workplace`, `id`, `idloc`; не принимать произвольный returnOrigin. Проверить 55/86 и `-1` по реальным данным до enum/ограничений. Возврат выполняется только после повторной проверки доступности записи и условий.

## Матрица окончательной сверки

Для каждой позиции `01_LEGACY_ANALYSIS.md` зафиксировать: legacy source line, Clayzor file, browser-сценарий, результат и отклонение. Отдельно проверить:

- root/пустое/закрытое расположение, длинный путь;
- default Closed=0 и forced query-фильтры;
- все семь характеристик и права;
- пять пустых/заполненных списков, sorting/paging и ссылки;
- printers/persons permission fallback;
- создание/переименование/закрытие/открытие;
- CRUD/MOVE розетки и return;
- Ctrl+F5, reconnect, отмена при отключённом черновике, справка/темы/плотности;
- desktop и 320–480 px, отсутствие множественных overlay и stale updates.

## Публикация

После зелёного полного набора собрать framework-dependent `Release -r win-x64`, проверить отсутствие чужих runtimes/logs/keys, обновить локальный test instance и подготовить Beta archive только по команде пользователя. Зафиксировать SHA артефакта, Git SHA и непроверенные Beta-only права/linked servers.

## Фактическая локальная приёмка

| Область | Legacy source | Clayzor | Браузер/проверка и результат |
|---|---|---|---|
| Состав Search | `Locations/Search.aspx.cs:628-742` | `Components/Pages/Locations/Search.razor` | `#55`: дерево и пять заполненных/пустых списков; `#199`: пустые секции; `id=0`: 34 узла без карточки и ошибок. Соответствует. |
| Дерево и иконки | `Locations/LocationData.ashx.cs:19-167` | `LocationTreeSource.cs`, `Search.razor(.cs)`, `wwwroot/styles` | 34 корневых узла, длинные пути, legacy-иконки без битых изображений; закрытые `#2–#6` найдены отдельным read-only SQL. Compact/Comfortable/ExtraCompact — 10/12/10 px, строки 22/32/22 px. |
| Query и return | `Locations/LocationData.ashx.cs:63-78` | `LocationSearchRoutes.cs`, `Search.razor.cs` | `id`, `idloc`, `socket`, `workplace`, `return`, `requestId`, `returnOrigin` разделены. Чужой origin отклонён; 55/86 запрещены сервером; `-1` проверен тестами. `id=0` исправлен: не восстанавливает прежний выбор. |
| Розетки | `Locations/Search.aspx.cs:748-868` | `Search.razor`, `LocationSocketData.cs`, `SocketForm.razor(.cs)` | Добавление доступно и при непустом списке. CRUD/MOVE покрыт тестами; успешная запись и return розетки не подтверждены: текущий `vwРозетки` пуст, SQL-права на запись отсутствуют. |
| Локальная сеть | `Locations/Search.aspx.cs:918-1045` | `Search.razor`, `LocationSearchData.cs`, `LocationNetworkConnections.cs` | `#55`: заполненный список, ссылки сети/Stack/сотрудников/изменившего. Подключённое оборудование стало ссылками через одну пакетную выборку, без N+1. Sorting/paging используют `ROW_NUMBER`. |
| Сотрудники и принтеры | `Locations/Search.aspx.cs:713-742,1047-1103` | `Search.razor(.cs)`, `LocationSearchModels.cs` | Ссылки сотрудников проверены; ближайший принтер и принтер по умолчанию получают ссылку на Search расположения при известном ID. Отсутствие принтера и permission fallback не вызывают ошибку. |
| Оборудование | `Locations/Search.aspx.cs:1106-1160` | `Search.razor` | `#55`: 6 строк, ссылки карточек и сотрудников, серверная пагинация. Соответствует. |
| Расположения лиц | `Locations/Search.aspx.cs:1180-1192` | `Search.razor`, `LocationSearchData.cs` | Пустой результат и permission fallback проверены. Ссылка `URI_person_form` рендерится только при настроенном URI; локальный URI не выдуман. |
| Характеристики | `Locations/Search.aspx.cs:675-708` | `Search.razor(.cs)`, `LocationWriteData.cs` | Все семь отображаются; при отсутствии UPDATE disabled. Взаимоисключение покрыто тестами; успешная запись не подтверждена SQL-правами. |
| LocationForm | `Locations/LocationForm.aspx.cs:170-264` | `LocationForm.razor(.cs)`, `LocationWriteData.cs` | Desktop/mobile и отмена проверены ранее; текущая регрессия не меняла форму. SQL-отказ сохраняет ввод и ClayErrorBar. Успешная запись не подтверждена. |
| SocketForm | `Locations/SocketForm.aspx.cs:161-233` | `SocketForm.razor(.cs)`, `LocationSocketData.cs` | Desktop/mobile, обязательность и отмена проверены. Из новой формы открыт Search, выбран «Арзамас», picker закрыт, значение возвращено в «Переместить в». |
| Меню и справка | `Kesco.Lib.Web.Menu.Inventory.V4/MainMenu.cs:69-129` | `Clayzor.Lib.Web.Menu.Queries`, `Components/App.razor` | Пункт 1010 активен: `/Locations/Search?idQuery=1010`; справка строится по URL. В IIS `/loc`: base, CSS, иконки и пункт меню содержат PathBase. Прямой `window.open` не добавляется. |
| Состояние и оформление | Общие FORM-01–09 | Controls + Locations | Тема `classic:light → classic:dark` применена и исходная восстановлена; три плотности; Ctrl+F5; черновик отключён (`clayDraftStore` отсутствует); видимых множественных overlay нет. |
| Responsive/stale | `Locations/Search.aspx` | `Search.razor(.cs)`, `app.css` | 390×844: `scrollWidth=390`, дерево 380 px, снимок проверен. Ответы прежнего расположения отбрасываются по generation и LocationId. Полноценный reconnect после разрыва circuit отдельно не воспроизводился. |

### Исправлено в ходе L05

- `id=0` открывает дерево с пустой корневой панелью вместо ошибки маршрута.
- Поздние ответы пяти списков не перезаписывают свежий выбор расположения.
- Восстановлены legacy-ссылки сотрудников, изменивших записи и принтеров; лица используют `URI_person_form` только при его наличии.
- Подключённое оборудование локальной сети получает ссылки одним пакетным SQL-запросом.

### Сборка и артефакт

- `dotnet build Clayzor.sln --no-restore --nologo -clp:ErrorsOnly` — 0 ошибок.
- Полный тестовый набор — **2583 passed, 0 failed, 1 skipped (2584 всего)**.
- `dotnet publish ... -c Release -r win-x64 --no-self-contained` — успешно; каталог `build/publish/Locations` не содержит чужих `runtimes`, logs или DataProtection keys.
- SHA-256 `Kesco.App.Web.Locations.dll`: `DAD0376A2C43E1D7CD78B70C9CBF90754DC87075B819F92297527596C0F645B3`.
- Локальный test instance: IIS site `Clayzor`, application `/loc`, pool `Clay_Locations`, `C:\WWWROOT_CLAYZOR\Locations`; проверен `http://localhost:9080/loc/Locations/Search?id=55`.
- Git L05: Locations `6d07197`, Entities `d3f4af1` (merge с удалённым main), Tests `70e252c` (merge с удалённым main).
- Beta archive не создавался; Beta-only права, linked servers и Beta URI не проверялись.
