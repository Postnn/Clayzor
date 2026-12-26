# Реестр редакторов для ClayEditorToolbar

Срез main после второй интеграции [7fd0a480e9e0](https://github.com/Postnn/Clayzor/commit/7fd0a480e9e0480ccab76a996930c783cfcc921b). Persons и MedicalTests исключены из области замены. Количество считается по компоненту, а не по URL, режиму создания или числу хостов.

**23 кандидата** — Inventory 14, Locations 2, Resources 2, Users 4, Stores 1. В Themes самостоятельных редакторов с заменяемой панелью не найдено. StoreEditor уже переведён и в число 23 не входит. Вложенные редакторы выделены ниже. Источник сведений — статическая сверка Razor и обработчиков на закреплённых версиях. Статус TODO означает план работ, а не подтверждение эквивалентности.

[Рабочий CSV](registry.csv) · [Снимки всех 23 панелей, условий и вызовов](commands.md) · [Цель запуска](GOAL.md)

## Очередность

| Волна | ID | Что проверить до следующей волны |
|---|---|---|
| 01 | ET-01–04 | Обычная карточка, импорт, две модели возврата и дополнительные кнопки |
| 02 | ET-05–11 | Удаление, роль, переменная доступность, восстановление и синхронизация |
| 03 | ET-12–15 | Пользовательские данные, файлы, встроенные режимы и связанные панели |
| 04 | ET-16–21 | Неполные панели, отсутствие отдельного Apply, нестандартные ключи и пакетные изменения |
| 05 | ET-22–23 | Создание и редактирование оборудования, меню, восстановление и дочерние окна |

Названия позиций совпадают с [реальным API](../../src/Clayzor.Lib.Web.Controls/Components/Form/ClayEditorToolbar.razor). BeforeOk, BeforeApply, BeforeRefresh, BeforeCancel и AfterCancel — именованные фрагменты RenderFragment. Внутри фрагмента сохранить порядок объявления. Знак «—» означает отсутствие дополнительных кнопок на верхней панели. В теле формы могут оставаться другие операции.

| ID | Приложение | Исходник | Дополнения | Условия и риски |
|---|---|---|---|---|
| ET-01 | Inventory | [ModelEquipmentForm](../../src/Kesco.App.Web.Inventory/Components/Pages/Equipment/ModelEquipmentForm.razor#L28) · Модель оборудования | — | Сохранить выбор модели, зависимые поля, проверку дублей и восстановление после ошибки. Проверить возврат владельцу. |
| ET-02 | Inventory | [PhoneTemplateForm](../../src/Kesco.App.Web.Inventory/Components/Pages/Equipment/PhoneTemplateForm.razor#L20) · Шаблон телефона | BeforeRefresh · Из файла → BrowseFileAsync | Сохранить выбор файла, запрет при !_canEdit или TemplateWriteBlocked, обработку отказа и повтор. Импорт меняет черновик, не инициирует запись. |
| ET-03 | Locations | [SocketForm](../../src/Kesco.App.Web.Locations/Components/Pages/Locations/SocketForm.razor#L15) · Розетка | — | Развести SaveAsync и ApplyAsync по результату. Сохранить привязку к расположению, возврат, уведомление списка и идентификатор после создания. |
| ET-04 | Users | [EmployeeFieldsEditor](../../src/Kesco.App.Web.Users/Components/Pages/EmployeeFieldsEditor.razor#L13) · Дополнительные поля сотрудника | BeforeRefresh · Оборудование → OpenReportAsync, Фотографии → OpenPhotosAsync | Обе только при пустом ReturnId или 0. Для отчёта нужен Report. Сохранить CanCommit, разблокировку в теле и возврат в вызывающее окно. |
| ET-05 | Inventory | [PhonePoolAttributeForm](../../src/Kesco.App.Web.Inventory/Components/Pages/Equipment/PhonePoolAttribute/PhonePoolAttributeForm.razor#L16) · Атрибут телефонного пула | BeforeCancel · Удалить → DeleteAsync | Только при существующем Attribute и !_deleted. Учитывать CanDeleteAttribute, CanCommit, подтверждение и повтор восстановления. Не терять _writePending. |
| ET-06 | Inventory | [NumPool](../../src/Kesco.App.Web.Inventory/Components/Pages/Telefon/NumPool.razor#L17) · Пул номеров | AfterCancel · Удалить → DeleteAsync | CanDelete, CanCommit. Сохранить связанные номера, подтверждение, восстановление и возврат родителю. Сохранить смысл SaveAsync(false). |
| ET-07 | Inventory | [BeelineParamsForm](../../src/Kesco.App.Web.Inventory/Components/Pages/Telefon/Beeline/BeelineParamsForm.razor#L17) · Параметры Билайн | — | «Сохранить» вызывает SaveAsync(false). Сохранить контекст телефона, ограничения редактирования, отдельное восстановление и возврат. |
| ET-08 | Inventory | [PhoneCodeEntityForm](../../src/Kesco.App.Web.Inventory/Components/Pages/TerritorialEntity/PhoneCodeEntityForm.razor#L16) · Телефонный код территории | AfterCancel · Удалить → DeleteAsync | CanDelete, CanCommitPhone. После операций обновить нужную территорию без повторной записи. |
| ET-09 | Inventory | [TerritorialEntityForm](../../src/Kesco.App.Web.Inventory/Components/Pages/TerritorialEntity/TerritorialEntityForm.razor#L16) · Территория | BeforeRefresh · Экспорт в 1С → OpenExportAsync, Удалить → DeleteTerritoryAsync | Для экспорта нужны сохранённый Id, URL и свободное окно. Удаление только CanDeleteTerritory, без Dirty и при CanCommit. Сохранить добавление кода и RetryParentRefreshAsync. |
| ET-10 | Inventory | [Tel](../../src/Kesco.App.Web.Inventory/Components/Pages/Telefon/Tel.razor#L37) · Телефон | BeforeRefresh · Копировать → CopyAsync, Удалить → DeleteAsync | Только существующий телефон и !_deleted. Удаление учитывает _canEdit, конфликт версии, TelWriteBlocked и HasPendingSync. Сохранить повтор синхронизации АТС и дочерние редакторы. |
| ET-11 | Inventory | [Net](../../src/Kesco.App.Web.Inventory/Components/Pages/Net/Net.razor#L18) · Сетевое подключение | BeforeCancel · Перезапустить PoE → RestartPoeAsync | Только Poe == 1. Сохранить блокировки операции, восстановление, повторы чтения и сверки. Не выполнять реальную перезагрузку порта в тестах. |
| ET-12 | Users | [UserFilling](../../src/Kesco.App.Web.Users/Components/Pages/UserFilling.razor#L29) · Заполнение данных пользователя | — | Сохранить сценарии возврата, повтор доставки и закрытие. Отделить повтор результата от новой записи. |
| ET-13 | Users | [PhotoUploadForm](../../src/Kesco.App.Web.Users/Components/Pages/PhotoUploadForm.razor#L13) · Загрузка фотографии | — | Проверить AddPhoto и AddPhotoDialog, выбор файла, чтение, предпросмотр, Saved и Cancelled. Внешнее «Закрыть» не потерять. Для Apply определить перечитывание загруженного фото без повторной отправки файла. |
| ET-14 | Resources | [ResourceLists](../../src/Kesco.App.Web.Resources/Components/Pages/ResourceLists.razor#L19) · Списки ресурсов организаций и сотрудников | — | Два семейства URL. Добавить полное чтение. Сохранить занятость ResourcePeople и пакетное применение точности, локальное редактирование и права. |
| ET-15 | Resources | [ResourceCard](../../src/Kesco.App.Web.Resources/Components/Pages/ResourceCard.razor#L20) · Ресурс | BeforeOk · Показать в справочнике ресурсов → Locate. BeforeRefresh · Добавить дочерний ресурс, Удалить, Копировать, Экспорт | Сохранить порядок Child, Delete, Copy, ExportAsync. Locate только отдельно, при !Creating и Locate.HasDelegate. Изменяющие команды только !Embedded, !Creating и Row.Editable, удаление и копирование при Parent > 0. Экспорт по роли учёта при !Creating. В Home встроенный режим без OK и с локальным сбросом требует отдельного решения. Не дублировать панель ResourceForm. |
| ET-16 | Inventory | [DutyEditor](../../src/Kesco.App.Web.Inventory/Components/Pages/Duty/DutyEditor.razor#L10) · Дежурство | — | Решение владельца от 26.12.2026. «Применить» сохраняет изменения и оставляет окно открытым. При установленном флажке «Подтверждаю закрытие дежурства» команда завершает дежурство (Closed = 1) и при наличии оснований оформляет отгул. Без флажка дежурство остаётся открытым. Сохранить проверки _saveControl, CompareAsync, KeepStalePlanAsync и повтор загрузки. |
| ET-17 | Inventory | [SlBlForm](../../src/Kesco.App.Web.Inventory/Components/Pages/Equipment/SlBlForm.razor#L12) · Редактор списков SL/BL | — | Сейчас SaveAsync, RefreshAsync, CloseAsync. Сохранить составной ключ адреса и вида списка, сверку конфликта, сырой текст и завершение черновика. |
| ET-18 | Inventory | [SimFmtnForm](../../src/Kesco.App.Web.Inventory/Components/Pages/Equipment/SimFmtnForm.razor#L17) · SIM_FMTN | AfterCancel · Удалить → DeleteAsync | Сейчас нет Apply. Сохранить CanDelete, CanCommit, смену префикса, восстановление и закрытие. Проверить смену ключа без потери черновика. |
| ET-19 | Locations | [LocationForm](../../src/Kesco.App.Web.Locations/Components/Pages/Locations/LocationForm.razor#L15) · Расположение | — | Нет отдельного Apply. Развести подтверждение сохранения и закрытие. Сохранить создание, смену родителя, связь с деревом и возврат вызывающему окну. |
| ET-20 | Users | [Workplace](../../src/Kesco.App.Web.Users/Components/Pages/Workplace.razor#L24) · Рабочее место | BeforeRefresh · Удалить → SubmitAsync(true) | Сейчас OK и Apply оба вызывают SubmitAsync(false). Разделить исходы и _completed. Удаление при _source.HasValue, Ready и !Protected. Проверить ключ и владельца окна. |
| ET-21 | Stores | [StoreOrder](../../src/Kesco.App.Web.Stores/Components/Pages/StoreOrder.razor#L20) · План отчёта по складам | AfterCancel · Закрыть → Request(0) | Групповой редактор. Сохранить Save(true/false), CanSave, Locked, порядок и выделение, вставку, смену отчёта и защиту от потери ввода. Прежний сброс Load(opened.Report,[]) не использовать вместо отмены. Не включать запись плана в обход прав. |
| ET-22 | Inventory | [EquipmentIns](../../src/Kesco.App.Web.Inventory/Components/Pages/Equipment/EquipmentIns.razor#L34) · Создание оборудования | BeforeCancel · Открыть созданное оборудование, Начать другое создание, Принять актуальный исходный контекст | Первые две команды при _createdEquipmentId и !CreationBlocked, третья при _draftNeedsReview и !_sourceUnavailable. Сохранить восстановление, копирование и подтверждённый ключ. Установить переход на редактор созданной записи без второго INSERT. |
| ET-23 | Inventory | [EquipmentForm](../../src/Kesco.App.Web.Inventory/Components/Pages/Equipment/EquipmentForm.razor#L34) · Редактирование оборудования | BeforeOk · меню Операции. BeforeRefresh · Детализация, Копировать. AfterCancel · Конфигурация, История имён | См. отдельную карту меню. Сохранить режимы SIM, UPS, сети, АТС и вложенные черновики. Повтор сверки, возврата или очистки после записи должен оставаться доступен при чистой форме. |

## ET-23 · меню «Операции»

Сохранить ClayMenu, ButtonOptions, якорь BottomLeft и раскрытие TopLeft. Условие показа ShowOperations. Блокировки — _loading, _saving, !_loaded, MainCloseInProgress и _mainDraftCancelled. Три пункта дают четыре подписи, сетевые варианты взаимно исключаются.

| Видимость | Действие | Обработчик |
|---|---|---|
| CanConfigurePhone | Настроить оборудование | ConfigurePhoneEquipmentAsync, отдельно от просмотра конфигурации |
| _canManageUps | Подключить к UPS | OpenUpsLinkDialogAsync |
| _canChangeNetwork и _networkAttachmentCount == 0 | Подключить к локальной сети | SetNetworkAttachmentAsync(true), иконка Link |
| _canChangeNetwork и _networkAttachmentCount > 0 | Отключить от локальной сети | SetNetworkAttachmentAsync(false), иконка LinkOff |

В BeforeRefresh сохранить ShowSimDetail → OpenSimDetailAsync и CopyAsync. В AfterCancel сохранить ShowPhoneConfig → OpenPhoneConfigAsync с проверкой _canViewPhoneConfig и ShowNetworkName → OpenNetworkNameHistoryAsync. Не потерять повторы загрузки, выбор версии при конфликте, сверку с АТС. Проверить обе стороны каждого ограничения на тестовом окружении.

## Вложенные редакторы и особые сценарии

Отдельная очередь проверки совместимости. Не подменять локальный Apply записью родителя и не вставлять стандартную панель внутрь DialogActions автоматически. Для каждого определить владельца записи и результата. Если потребуется расширение контракта, вынести вопрос отдельно.

| Область | Компоненты | Обязательная проверка |
|---|---|---|
| Inventory | [EquipmentAccountDialog](../../src/Kesco.App.Web.Inventory/Components/Pages/Equipment/Details/EquipmentAccountDialog.razor), [EquipmentSimDialog](../../src/Kesco.App.Web.Inventory/Components/Pages/Equipment/Details/EquipmentSimDialog.razor) | Повтор чтения, удаление, Apply, OK и локальная отмена. Текущая дата и заполнение данных SIM. Не раскрывать секреты. |
| Inventory | [EquipmentComputerDialog](../../src/Kesco.App.Web.Inventory/Components/Pages/Equipment/Details/EquipmentComputerDialog.razor), [EquipmentUpsDialog](../../src/Kesco.App.Web.Inventory/Components/Pages/Equipment/Details/EquipmentUpsDialog.razor) | Локальный Apply, OK, отмена, список серверов UPS и отложенные изменения. |
| Inventory | [EquipmentAccountingDialog](../../src/Kesco.App.Web.Inventory/Components/Pages/Equipment/Details/EquipmentAccountingDialog.razor), [EquipmentLicenseDialog](../../src/Kesco.App.Web.Inventory/Components/Pages/Equipment/Details/EquipmentLicenseDialog.razor), [EquipmentLocationDialog](../../src/Kesco.App.Web.Inventory/Components/Pages/Equipment/Details/EquipmentLocationDialog.razor), [EquipmentPhoneDialog](../../src/Kesco.App.Web.Inventory/Components/Pages/Equipment/Details/EquipmentPhoneDialog.razor), [EquipmentResponsibleDialog](../../src/Kesco.App.Web.Inventory/Components/Pages/Equipment/Details/EquipmentResponsibleDialog.razor), [EquipmentSimServiceDialog](../../src/Kesco.App.Web.Inventory/Components/Pages/Equipment/Details/EquipmentSimServiceDialog.razor), [EquipmentSoftwareDialog](../../src/Kesco.App.Web.Inventory/Components/Pages/Equipment/Details/EquipmentSoftwareDialog.razor), [EquipmentUpsLinkDialog](../../src/Kesco.App.Web.Inventory/Components/Pages/Equipment/Details/EquipmentUpsLinkDialog.razor), [EquipmentUpsTestDialog](../../src/Kesco.App.Web.Inventory/Components/Pages/Equipment/Details/EquipmentUpsTestDialog.razor) | Решение владельца, локальный результат, отмена без изменения родителя, повторное открытие и сохранение вложенного ввода. |
| Inventory | [PhoneParallelCallDialog](../../src/Kesco.App.Web.Inventory/Components/Pages/Telefon/PhoneParallelCallDialog.razor), [NumPoolUseSection](../../src/Kesco.App.Web.Inventory/Components/Pages/Telefon/NumPoolUseSection.razor) | Условное удаление и возврат параллельного вызова. Секция использования номера не является самостоятельной карточкой. |
| Resources | [ExUnit](../../src/Kesco.App.Web.Resources/Components/Pages/ExUnit.razor), [ResourcePeople](../../src/Kesco.App.Web.Resources/Components/Pages/ResourcePeople.razor), [ResourcePermissions](../../src/Kesco.App.Web.Resources/Components/Pages/ResourcePermissions.razor), [ResourceTypes](../../src/Kesco.App.Web.Resources/Components/Pages/ResourceTypes.razor) | Смена единиц, удаление, пакетные и построчные действия. Проверить локальный выбор и отдельные точки фиксации. |
| Themes | [GrantDialog](../../src/Kesco.App.Web.Themes/Components/Pages/GrantDialog.razor), [Filter](../../src/Kesco.App.Web.Themes/Components/Pages/Filter.razor) | Сохранение права, отмена выдачи, добавление, перечитывание и отзыв. Проверить право и получателя результата. |
| Users | [PhotoCrop](../../src/Kesco.App.Web.Users/Components/Pages/PhotoCrop.razor), [AddPhotoDialog](../../src/Kesco.App.Web.Users/Components/Pages/AddPhotoDialog.razor) | Начало кадрирования, сохранение, отмена, возврат к загрузке. Общий PhotoUploadForm учитывать один раз. |

### Что остаётся у владельцев

- Locations/Search — встроенная запись розетки SaveInlineSocketAsync и добавление через ClayGrid. Не менять выбор расположения на сохранение сущности.
- Resources/ResourceNodeMenu — «Открыть», «Редактировать», «Добавить дочерний», «Копировать», «Удалить». Проверить разрешения и возврат к дереву.
- Inventory/TerritorialEntitySearch — «Территории в …» и «Телефонные коды в …» вызывают ShowPhoneCodes(false/true). Оба пункта остаются у дерева.
- Inventory/LocationFact — поток сканера и сверки. Сохранить подтверждение, сравнение и отмену. В ET-23 не включать диалог просмотра истории имён, диалог разбора конфликтов или экспорта.
- Users/Photos — «Добавить», «Печать пропуска», «Печать фотографий» остаются у альбома. Users/AddPhoto сохраняет «Закрыть» владельца. Users/PhotoList и ReplacementHistory — списки.
- Themes/PersonLists и Search, Users/Search, Inventory/Finder и FinderTel — выбор и поиск. Inventory/PingHost — диагностика. Stores/StorePerson — печать и очистка. Не заменять их команды CRUD-кнопками.
- Stores/StoreEditor уже использует ClayEditorToolbar. Это контрольный потребитель с «Экспорт в 1С» и «Повторить возврат». Повторять доставку без повторного вызова процедуры.

## Контроль полноты

При сканировании шести приложений найдено 31 использование обычного ClayToolbar. В основной очереди 23, за её границей восемь — Finder, FinderTel, PingHostPage, Locations/Search, StorePerson, Themes/Search, AddPhoto, Photos. В дополнение проверены ClayEntityForm без собственной панели, DialogActions, одиночные ClayToolbarButton, меню и обработчики сохранения. Отдельно проверять код, формирующий команды программно. Контрольные снимки не заменяют проверки поведения.

### Закреплённые версии

- `src/Clayzor.Lib.Web.Controls` — `077eb45b2ad0f67e77e6b6bfbb518dee03528d22`
- `src/Kesco.App.Web.Inventory` — `7bbbd77c39ba8a7c2ae9fc1347e2a06c5ad751d8`
- `src/Kesco.App.Web.Locations` — `7687f56c077b3740c71eb331158906944c506789`
- `src/Kesco.App.Web.Resources` — `ca180bc780b3f881dd1f3d13b98fd14c6bbb6aa4`
- `src/Kesco.App.Web.Stores` — `ed498686ce01066f75fd436117682fd27fece0d7`
- `src/Kesco.App.Web.Themes` — `302772de0e18076a2a82dd3582766089e77d1250`
- `src/Kesco.App.Web.Users` — `6e4ed66a08966908c683280218ec6a23339bfc0b`
- `tests/Clayzor.Lib.Web.Controls.Tests` — `8c95e330c81df8ef901311ce5201020b2962883a`
