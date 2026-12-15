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
| Дерево и иконки | `Locations/LocationData.ashx.cs:19-167` | `LocationTreeSource.cs`, `Search.razor(.cs)`, `wwwroot/styles` | 34 корневых узла, длинные пути, legacy-иконки без битых изображений; закрытые `#2–#6` найдены отдельным read-only SQL. Comfortable/Compact/ExtraCompact — 16/14/12 px с gap 4/3/2 px, строки 32/22/22 px. Общий `ClayTreePanel` изменяет ширину мышью и клавиатурой. |
| Query и return | `Locations/LocationData.ashx.cs:63-78` | `LocationSearchRoutes.cs`, `Search.razor.cs` | `id`, `idloc`, `socket`, `workplace`, `return`, `requestId`, `returnOrigin` разделены. Чужой origin отклонён; 55/86 запрещены сервером; `-1` проверен тестами. `id=0` исправлен: не восстанавливает прежний выбор. |
| Розетки | `Locations/Search.aspx.cs:748-868` | `Search.razor`, `LocationSocketData.cs`, `SocketForm.razor(.cs)` | Добавление последней строкой доступно при любом числе записей; после сохранения открывается следующая пустая строка. Release: REL_TMP создана и удалена, исходный список восстановлен. Редактирование выполняется в отдельной `SocketForm` с перемещением. Return расположения подтверждён; return розетки не проверен, поскольку текущий Clayzor не содержит вызывающей формы для этого режима. |
| Локальная сеть | `Locations/Search.aspx.cs:918-1045` | `Search.razor`, `LocationSearchData.cs`, `LocationNetworkConnections.cs` | `#55`: заполненный список, ссылки сети/Stack/сотрудников/изменившего. Подключённое оборудование стало ссылками через одну пакетную выборку, без N+1. Sorting/paging используют `ROW_NUMBER`. |
| Сотрудники и принтеры | `Locations/Search.aspx.cs:713-742,1047-1103` | `Search.razor(.cs)`, `LocationSearchModels.cs` | Ссылки сотрудников проверены; ближайший принтер и принтер по умолчанию получают ссылку на Search расположения при известном ID. Отсутствие принтера и permission fallback не вызывают ошибку. |
| Оборудование | `Locations/Search.aspx.cs:1106-1160` | `Search.razor` | `#55`: 6 строк, ссылки карточек и сотрудников, серверная пагинация. Соответствует. |
| Расположения лиц | `Locations/Search.aspx.cs:1180-1192` | `Search.razor`, `LocationSearchData.cs` | Пустой результат и permission fallback проверены. Ссылка `URI_person_form` рендерится только при настроенном URI; локальный URI не выдуман. |
| Характеристики | `Locations/Search.aspx.cs:675-708` | `Search.razor(.cs)`, `LocationWriteData.cs` | Все семь отображаются; при отсутствии UPDATE disabled. Взаимоисключение покрыто тестами. Запись характеристик и мгновенная смена иконки без перезагрузки ветки подтверждены. |
| LocationForm | `Locations/LocationForm.aspx.cs:170-264` | `LocationForm.razor(.cs)`, `LocationWriteData.cs` | Desktop/mobile и отмена проверены. Создание, переименование, закрытие и повторное открытие подтверждены; тестовое расположение удалено. SQL-отказ сохраняет ввод и ClayErrorBar. |
| SocketForm | `Locations/SocketForm.aspx.cs:161-233` | `SocketForm.razor(.cs)`, `LocationSocketData.cs` | Desktop/mobile, обязательность и отмена проверены. Из новой формы открыт Search, выбран «Арзамас», picker закрыт, значение возвращено в «Переместить в». |
| Меню и справка | `Kesco.Lib.Web.Menu.Inventory.V4/MainMenu.cs:69-129` | `Clayzor.Lib.Web.Menu.Queries`, `Components/App.razor` | Пункт 1010 активен: `/Locations/Search?idQuery=1010`; справка строится по URL. В IIS `/loc`: base, CSS, иконки и пункт меню содержат PathBase. Прямой `window.open` не добавляется. |
| Состояние и оформление | Общие FORM-01–09 | Controls + Locations | Тема `classic:light → classic:dark` применена и исходная восстановлена; три плотности; Ctrl+F5; черновик отключён (`clayDraftStore` отсутствует); видимых множественных overlay нет. |
| Responsive/stale | `Locations/Search.aspx` | `Search.razor(.cs)`, `app.css` | 390×844: `scrollWidth=390`, панель 380 px, разделитель скрыт, footer совпадает с нижней границей; снимок проверен. Ответы прежнего расположения отбрасываются по generation и LocationId. Reconnect после контролируемой остановки/запуска подтверждён интерактивным выбором. |

### Исправлено в ходе L05

- `id=0` открывает дерево с пустой корневой панелью вместо ошибки маршрута.
- Поздние ответы пяти списков не перезаписывают свежий выбор расположения.
- Восстановлены legacy-ссылки сотрудников, изменивших записи и принтеров; лица используют `URI_person_form` только при его наличии.
- Подключённое оборудование локальной сети получает ссылки одним пакетным SQL-запросом.

### Сборка и артефакт

- `dotnet build Clayzor.sln -c Release` — 0 ошибок.
- `dotnet test ... -c Release --filter 'FullyQualifiedName!~Browser'` — **2673 passed, 0 failed, 0 skipped**, включая regression `DefaultFilter_DoesNotBlockSelectionRestore`. Полная компиляция тестового проекта в текущем дереве блокируется чужим незавершённым `UserRedirector`; проверка выполнена на собранной Release DLL.
- Платформа: `AddClayDeployment`, `RequireConnection`, `UseClayStaticFiles`, общие `ClayAssetHead`/`ClayAssetScripts`, `ClayTreePanel`; в csproj задан `AspNetCoreHostingModel=OutOfProcess`.
- Пакет `C:\ClayzorPackages\Locations-20261215-202914-992.zip` сформирован через `build/Publish-ClayRelease.ps1`; 140 файлов. SHA-256 архива `BBC7C359CF271178D0737893D64E94C1DF4400CF0B7DC4DCF91E2CE97201278D`, DLL `E8181EEC37477F4C1637B8549D7E04661BA5E39ED8738BC503F99DFCB528B4A4`.
- Общие зависимости: `Libraries-8BF46A2390D0F6756E23527719E074A971C9D6BD61F3F8F27EC4CF6D7BC7B147.zip`. В пакете OutOfProcess, forwardWindowsAuthToken, нет локальных URI/connection strings, DevelopmentConnections, keys/logs и дубля Clayzor static content.
- Styles `20261215-203008-244` опубликован и установлен: SHA-256 `0EEF5ADAE79E973D87AB3EA149E61FEAC51BA143095496F819050033D683F390`. Пакеты установлены на IIS 9081 по команде владельца: 7 маршрутов HTTP 200, 49 ресурсов, SignalR для 3 приложений.
- `InvLocTreeState`: штатный `Closed=false` больше не блокирует `RestoreStateAsync`. После открытия без `id` на 5021 и 9081 восстановлены `#251 Гатчина`, раскрытая ветка и navy-подсветка; пользовательский фильтр сохраняет приоритет над состоянием.
- `SocketForm` получил «Применить» по контракту Inventory: `CanSave` активен только при изменениях; сохранение не закрывает форму, перечитывает исходный снимок и обновляет родителя. Проверено на 5021 и 9081, mobile 390 px — без переполнения.
- Beta archive не создавался; Beta-only права, linked servers и Beta URI не проверялись.


### Дополнение: сетевые фильтры и артефакт 20261215-210100-728

- Локальная сеть: сервисная колонка не имеет заголовка; восемь колонок поддерживают фильтр по значению. В dev проверены список реальных значений, применение и снятие фильтра. Для сотрудников и оборудования используется тот же общий механизм; `IT` остаётся предустановленным и отображается через `ClayCheckbox`.
- Профильные тесты — **44 passed**. Полный **2673 passed** относится к предшествующему no-build прогону; после последних сетевых правок выполнены профильные тесты и браузерная проверка.
- Пакет `Locations-20261215-210100-728.zip`: SHA-256 `B7ADBF4CBB1ACB64480435385E19103A5136D3C9231F9BFD8371F9C81BA01595`, DLL `C3E26CE0F97668E1EA44DC71F1FFB4ABB8C0F63CFB1C9469FE8558ACAEB57536`, Libraries `F3A23D6741A2D32EF351960A39A88E7061163FE842B15486D00C02490AC45CC0`.
- Установка IIS отложена штатной защитой общих зависимостей: текущие Inventory/Locations/Users имеют MudBlazor 9.15, новый пакет — 9.16. Файлы IIS не заменялись; необходимо согласованное обновление зависимых приложений и повторная проверка всех маршрутов.


### Итоговая IIS-приёмка MudBlazor 9.16

- Установлен пакет `Locations-20261215-212853-515.zip`, SHA-256 `808BA592ADE0857C8EA9BDB4A540F1BDDC47B9FCC13E21818BA65FC10FF4A859`; одновременно обновлены Inventory, Users и Styles до совместимого комплекта Libraries `F3A23D6741A2D32EF351960A39A88E7061163FE842B15486D00C02490AC45CC0`.
- Release-сборка — 0 ошибок; полный небраузерный набор — **2708 passed**. `Test-ClayIis.ps1` — 7 маршрутов HTTP 200, 49 ресурсов, SignalR трёх приложений.
- Chrome `http://localhost:9081/Locations/Search?id=55`: сервисная колонка сети без заголовка, 8 фильтров; фильтр «Примечания» реально сузил 6 строк до 5 и восстановил 6. Предустановленный `ИТ` оставляет 5 строк оборудования. Ошибок интерфейса и ClayErrorBar нет.
