# Inventory — реестр построчной сверки NTF

Основа — 35 страниц ASPX из `Kesco.App.Web.V4.Inventory/Inventory` (legacy `12a6efa`). Точки входа Clayzor зафиксированы по локальному суперпроекту `0b39f40`, Inventory `dadb69f`. Пути Razor ниже относительно `src/Kesco.App.Web.Inventory/Components/Pages`, расширение `.razor` опущено. Наличие аналога не означает совпадения поведения. Порядок работы и журнал — в [оркестраторе](ORCHESTRATOR.md).

**Статусы:** «Очередь» — есть точка входа; «Пакет» — есть отчёт и тесты, но интеграция не подтверждена; «Частично» — осталось проверить указанную ветку; «Интегрировано» — подтверждены проверка формы, commit, push и merge. Без отдельного подтверждения статус NTF не распространяется на все проверки записи или все варианты UI.

Всего 45 позиций. Формы F01–F35 занимают позиции 01–35, дополнительные строки диалогов D01–D10 — позиции 36–45. Номер отражает место строки в реестре, а не процент или порядок фактического завершения.

## Legacy → Clayzor

| ID | Legacy ASPX | Точка сверки Clayzor | Статус / фокус |
|---|---|---|---|
| F01 | Equipment/SIM_form | Equipment/Details/EquipmentSimDialog | Интегрировано с обновлением ссылок этого пакета. [Результат и проверки](F01_SIM_RESULT.md) |
| F02 | Duty/duty_form | Duty/DutyPage + Duty/DutyEditor | Интегрировано с обновлением ссылок этого пакета. [Результат и проверки](F02_DUTY_RESULT.md) |
| F03 | Equipment/AdditionalService_form | Equipment/Details/EquipmentSimServiceDialog | Интегрировано с обновлением ссылок этого пакета. [Результат и проверки](F03_SIM_SERVICE_RESULT.md) |
| F04 | Equipment/Equipment_form | Equipment/EquipmentForm | Интегрировано с обновлением ссылок этого пакета. [Построчная карта](F04_NTF_MATRIX.md) и [результат](F04_EQUIPMENT_RESULT.md). D01–D06 проверены в контексте оборудования |
| F05 | Equipment/Computer_form | Equipment/Details/EquipmentComputerDialog | Интегрировано с обновлением ссылок этого пакета. [Карта](F05_NTF_MATRIX.md) и [результат](F05_COMPUTER_RESULT.md) |
| F06 | Equipment/EquipmentBuxMove_form | Equipment/Details/EquipmentAccountingDialog | Интегрировано с обновлением ссылок этого пакета. [Карта](F06_NTF_MATRIX.md) и [результат](F06_ACCOUNTING_RESULT.md) |
| F07 | Equipment/EquipmentLogin_form | Equipment/Details/EquipmentAccountDialog | Интегрировано с обновлением ссылок этого пакета. [Карта](F07_NTF_MATRIX.md) и [результат](F07_ACCOUNT_RESULT.md) |
| F08 | Equipment/InstallSoft | Equipment/Details/EquipmentSoftwareDialog | Интегрировано с обновлением ссылок этого пакета. [Карта](F08_NTF_MATRIX.md) и [результат](F08_SOFTWARE_RESULT.md) |
| F09 | Equipment/LinkUps | Equipment/Details/EquipmentUpsLinkDialog + EquipmentUpsDialog + EquipmentUpsTestDialog | Интегрировано с обновлением ссылок этого пакета. [Карта](F09_NTF_MATRIX.md) и [результат](F09_UPS_RESULT.md) |
| F10 | Equipment/LocationEquipment_form | Equipment/Details/EquipmentLocationDialog | Интегрировано с обновлением ссылок этого пакета. [Карта](F10_NTF_MATRIX.md) и [результат](F10_EQUIPMENT_LOCATION_RESULT.md) |
| F11 | Equipment/ResponsibleEquipment_form | Equipment/Details/EquipmentResponsibleDialog | Интегрировано с обновлением ссылок этого пакета. [Карта](F11_NTF_MATRIX.md) и [результат](F11_RESPONSIBLE_RESULT.md) [Merge 0e19462](https://github.com/Postnn/Clayzor/commit/0e19462a420e8e70e2a1309ae63609812617f46e) |
| F12 | Equipment/Soft_form | Equipment/Details/EquipmentLicenseDialog | Интегрировано с обновлением ссылок этого пакета. [Карта](F12_NTF_MATRIX.md) и [результат](F12_LICENSE_RESULT.md) [Merge 0eb53f0](https://github.com/Postnn/Clayzor/commit/0eb53f07fec9ac533f062e7d685c18f788c70800) |
| F13 | Equipment/EquipmentIns | Equipment/EquipmentIns | Интегрировано с обновлением ссылок этого пакета. [Карта](F13_NTF_MATRIX.md) и [результат](F13_CREATION_RESULT.md) [Merge beb3199](https://github.com/Postnn/Clayzor/commit/beb31992fe933b3e98c5f93d0c3ec1181d4fc0ef) |
| F14 | Equipment/ModelEquipmentForm | Equipment/ModelEquipmentForm | Интегрировано с обновлением ссылок этого пакета. [Карта](F14_NTF_MATRIX.md) и [результат](F14_MODEL_RESULT.md) [Merge c80fedd](https://github.com/Postnn/Clayzor/commit/c80fedd8043cd7458eb4ac129f893a3945393c2c) |
| F15 | Equipment/PhoneTemplateForm | Equipment/PhoneTemplateForm | Интегрировано с обновлением ссылок этого пакета. [Карта](F15_NTF_MATRIX.md) и [результат](F15_PHONE_TEMPLATE_RESULT.md) [Merge 6b5c6ed](https://github.com/Postnn/Clayzor/commit/6b5c6ed10ed97fb4b731fb3ef0a1a16583494c84) |
| F16 | Equipment/PhonePoolAtribute_form | Equipment/PhonePoolAttribute/PhonePoolAttributeForm | Интегрировано с обновлением ссылок этого пакета. [Карта](F16_NTF_MATRIX.md) и [результат](F16_PHONE_POOL_ATTRIBUTE_RESULT.md) [Merge 7a39de3](https://github.com/Postnn/Clayzor/commit/7a39de3e3bd9e6f5fb2e034ad5d09c2fb99f9cc8) |
| F17 | Equipment/SlBl_form | Equipment/SlBlRoute → Equipment/SlBlForm | Интегрировано с обновлением ссылок этого пакета. [Карта](F17_NTF_MATRIX.md) и [результат](F17_SLBL_RESULT.md) [Merge 38e353a](https://github.com/Postnn/Clayzor/commit/38e353a9b6691e61011b1ba438174c145f6c02ec) |
| F18 | Equipment/SIM_FMTN | Equipment/SimFmtnForm | Интегрировано с обновлением ссылок этого пакета. [Карта](F18_NTF_MATRIX.md) и [результат](F18_FMTN_RESULT.md) [Merge 8ebcf38](https://github.com/Postnn/Clayzor/commit/8ebcf38c5f7103652aa1415d677fde92cde104cc) |
| F19 | Equipment/PingHost | Equipment/PingHost/PingHostPage | Интегрировано с обновлением ссылок этого пакета. [Карта](F19_NTF_MATRIX.md) и [результат](F19_PING_HOST_RESULT.md) [PR #22](https://github.com/Postnn/Clayzor/pull/22) |
| F20 | Inv/LocationFact | Inv/LocationFact | Интегрировано с обновлением ссылок этого пакета. [Карта](F20_NTF_MATRIX.md) и [результат](F20_LOCATION_FACT_RESULT.md) [PR #23](https://github.com/Postnn/Clayzor/pull/23) |
| F21 | Telefon/Tel | Telefon/Tel | Интегрировано с обновлением ссылок этого пакета. [Карта](F21_NTF_MATRIX.md) и [результат](F21_TEL_RESULT.md) [PR #24](https://github.com/Postnn/Clayzor/pull/24). D07 отдельно |
| F22 | Telefon/NumPool | Telefon/NumPool + Telefon/NumPoolUseSection | Интегрировано с обновлением ссылок этого пакета. [Карта](F22_NTF_MATRIX.md) и [результат](F22_NUM_POOL_RESULT.md) [PR #25](https://github.com/Postnn/Clayzor/pull/25) |
| F23 | Telefon/BeelineParams | Telefon/Beeline/BeelineParamsForm | Интегрировано с обновлением ссылок этого пакета. [Карта](F23_NTF_MATRIX.md) и [результат](F23_BEELINE_PARAMS_RESULT.md) [PR #26](https://github.com/Postnn/Clayzor/pull/26) |
| F24 | Net/Net | Net/Net | Интегрировано с обновлением ссылок этого пакета. [Карта](F24_NTF_MATRIX.md) и [результат](F24_NET_RESULT.md) [PR #27](https://github.com/Postnn/Clayzor/pull/27) |
| F25 | TerritorialEntity/TerritorialEntity_form | TerritorialEntity/TerritorialEntityForm + TerritorialEntityCardBase | Интегрировано с обновлением ссылок этого пакета. [Карта](F25_NTF_MATRIX.md) и [результат](F25_TERRITORIAL_ENTITY_RESULT.md) [PR #28](https://github.com/Postnn/Clayzor/pull/28) |
| F26 | TerritorialEntity/PhoneCodeEntity_form | TerritorialEntity/PhoneCodeEntityForm + TerritorialEntityCardBase | Интегрировано с обновлением ссылок этого пакета. [Карта](F26_NTF_MATRIX.md) и [результат](F26_PHONE_CODE_ENTITY_RESULT.md) [PR #29](https://github.com/Postnn/Clayzor/pull/29) |
| F27 | TerritorialEntity/TerritorialEntity_search | TerritorialEntity/TerritorialEntitySearch | Интегрировано с обновлением ссылок этого пакета. [Карта](F27_NTF_MATRIX.md) и [результат](F27_TERRITORIAL_SEARCH_RESULT.md) [PR #30](https://github.com/Postnn/Clayzor/pull/30) |
| F28 | TypeEquipment/TypeEquipmentMenu | Equipment/TypeEquipmentMenu | Интегрировано с обновлением ссылок этого пакета. [Карта](F28_NTF_MATRIX.md) и [результат](F28_TYPE_EQUIPMENT_MENU_RESULT.md) [PR #31](https://github.com/Postnn/Clayzor/pull/31) |
| F29 | Maintenance | Maintenance/MaintenancePage | Интегрировано с обновлением ссылок этого пакета. [Карта](F29_NTF_MATRIX.md) и [результат](F29_MAINTENANCE_RESULT.md) [PR #32](https://github.com/Postnn/Clayzor/pull/32) |
| F30 | Reports/Modifications | Reports/Modifications | Интегрировано с обновлением ссылок этого пакета. [Карта](F30_NTF_MATRIX.md) и [результат](F30_MODIFICATIONS_RESULT.md) [PR #33](https://github.com/Postnn/Clayzor/pull/33) |
| F31 | Default/Finder | Default/Finder | Интегрировано с обновлением ссылок этого пакета. [Карта](F31_NTF_MATRIX.md) и [результат](F31_FINDER_RESULT.md) [PR #34](https://github.com/Postnn/Clayzor/pull/34) |
| F32 | Default/FinderTel | Default/FinderTel | Интегрировано с обновлением ссылок этого пакета. [Карта](F32_NTF_MATRIX.md) и [результат](F32_FINDER_TEL_RESULT.md) [PR #35](https://github.com/Postnn/Clayzor/pull/35) |
| F33 | default | Home + оболочка и меню Inventory | Завершено. [Карта](F33_NTF_MATRIX.md), [результат](F33_HOME_RESULT.md), [PR #36](https://github.com/Postnn/Clayzor/pull/36) |
| F34 | Default/Grid | Home → ClayGrid | Завершено. [Карта](F34_NTF_MATRIX.md), [результат](F34_GRID_RESULT.md), [PR #37](https://github.com/Postnn/Clayzor/pull/37) |
| F35 | Default/Print | ClayGrid → генерация печати | Завершено. [Карта](F35_NTF_MATRIX.md), [результат](F35_PRINT_RESULT.md), [PR #38](https://github.com/Postnn/Clayzor/pull/38) |

## Диалоги без собственной строки ASPX

Окна, уже однозначно привязанные к ASPX, проверяются в строках F. Ниже — дополнительные сценарии. Общий диалог проверять в вызывающих контекстах, даже если его компонент уже сверялся.

| ID | Диалог / семейство | Владелец и что проверить | Статус |
|---|---|---|---|
| D01 | Equipment/Details/EquipmentPhoneDialog | F04. Срок возврата телефона, значения и отмена | Завершено. [Карта](D01_NTF_MATRIX.md), [результат](D01_PHONE_RETURN_RESULT.md), [PR #39](https://github.com/Postnn/Clayzor/pull/39) |
| D02 | Equipment/Details/EquipmentNetworkNameHistoryDialog | F04. Просмотр истории, пустой результат и ошибка | Завершено. [Карта](D02_NTF_MATRIX.md), [результат](D02_NETWORK_HISTORY_RESULT.md), [PR #40](https://github.com/Postnn/Clayzor/pull/40) |
| D03 | ConfirmDialog и подтверждения без отдельного Razor | Вызывающие формы, в частности оборудование, Net, территория, SlBl. Текст, ответы, побочные эффекты | Завершено. [Карта](D03_NTF_MATRIX.md), [результат](D03_CONFIRMATIONS_RESULT.md), [PR #41](https://github.com/Postnn/Clayzor/pull/41) |
| D04 | ClayEditorCancelDialog | Вызывающие редакторы. Развести отмену формы и управление черновиком, сверить действующие правила и достижимость | Завершено. [Карта](D04_NTF_MATRIX.md), [результат](D04_EDITOR_CANCEL_RESULT.md), [PR #42](https://github.com/Postnn/Clayzor/pull/42) |
| D05 | ClaySelect и внешние справочники | Все вызывающие формы. Быстрый ввод, выбор, пустой результат, отказ загрузки, retry, отмена | Завершено. [Карта](D05_NTF_MATRIX.md), [результат](D05_SELECT_RESULT.md), [PR #43](https://github.com/Postnn/Clayzor/pull/43) |
| D06 | ClayErrorBar и просмотр деталей ошибки | Все вызывающие формы. Текст, место, детализация SQL по проектным правилам, отсутствие дубля | Завершено. [Карта](D06_NTF_MATRIX.md), [результат](D06_ERROR_DETAILS_RESULT.md), [PR #44](https://github.com/Postnn/Clayzor/pull/44) |
| D07 | Telefon/PhoneParallelCallDialog | F21. Где открывается, поля, подтверждение/отмена, применение результата | Завершено. [Карта](D07_NTF_MATRIX.md), [результат](D07_PARALLEL_CALL_RESULT.md), [PR #45](https://github.com/Postnn/Clayzor/pull/45) |
| D08 | TerritorialEntity/DraftConflictDialog | F25–F26. Подтвердить достижимость; не восстанавливать управление черновиками ради паритета | Завершено. [Карта](D08_NTF_MATRIX.md), [результат](D08_FIELD_CONFLICT_RESULT.md), [PR #46](https://github.com/Postnn/Clayzor/pull/46) |
| D09 | ClayGrid: колонки, фильтры, выбор колонок для печати/Excel | F30, F34, F35 и другие использующие гриды. Применение, отмена, пустой выбор, ошибки и формат вывода | Завершено. [Карта](D09_NTF_MATRIX.md), [результат](D09_GRID_DIALOG_RESULT.md), [PR #47](https://github.com/Postnn/Clayzor/pull/47) |
| D10 | Окна переходов, встроенные редакторы и меню действий | Helper/JS и условные рендеры. Экспорт в 1С через встроенный iframe проверен без запуска реального экспорта. | Завершено. [Карта](D10_NTF_MATRIX.md), [результат](D10_WINDOWS_RESULT.md), [PR #48](https://github.com/Postnn/Clayzor/pull/48) |

Тестовые маршруты `/tree-test`, `/menu-test`, `/select-test` не входят в реестр. Для окон без отдельной legacy-страницы проверять inline-разметку, вызывающий обработчик и его JavaScript. Соответствие конкретному ASPX не предполагать без источника.
