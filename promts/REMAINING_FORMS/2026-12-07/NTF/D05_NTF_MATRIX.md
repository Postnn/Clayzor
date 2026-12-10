# 40 из 45 (D05) — ClaySelect и внешние справочники

Сверены общий контрол, источники, формы-клиенты и реальные точки внешнего возврата. Ни выбор, ни отмена сами по себе не сохраняют сущность. Независимые точки записи остаются в родительской форме.

| Legacy | Условие, текст, тип и исход | Clayzor |
|---|---|---|
| `Kesco.Lib.Web.Controls.V4/Select.cs:385–411,836–852,1853–1894`, `ResContainer.ru.resx:2089–2090` | Поиск, выбор/автовыбор единственного значения и фокус. Пустая успешная выдача показывает «Ничего не найдено.» либо предложение расширенного поиска. | `ClaySelect` сохраняет явные Enter, blur и многоточие, признак дополнительных строк блокирует ложную уникальность. Восстановлен точный текст пустой выдачи. Пустой ответ не предлагает повтор после ошибки. |
| `Select.cs:314–411`, `DBSelect.cs:81–108` | Рендер привязан к выполненному чтению. Отказ чтения не должен приводить к выбору старой строки. Отдельного контракта повторной попытки в старом popup нет. | До правки ошибку печатали в двух местах, а после переоткрытия стрелки и Enter могли выбрать невидимую строку предыдущего чтения. Теперь сбой закрывает popup, показывает одно сообщение у поля и очищает предыдущие строки до поиска. Повтор читает текущий запрос, не выбирает автоматически. |
| `DBSelect.cs:81–108`, специализированные `FillSelect`/`GetObjectById` | Видимый текст и ID — разные данные. Успешное отсутствие записи не означает потерю связи, исключение не означает пустую выборку. | ClaySelect сохраняет ID и текст при техническом сбое. В 20 производственных источниках поиск и восстановление теперь используют обязательное чтение с отменой и исходным SQL-исключением. Запрос лиц остался хранимой процедурой. При чтении только для просмотра повторно разрешается подпись того же ID без `ValueChanged`; отключённый контрол остаётся неинтерактивным. |
| `Kesco.Lib.Web.DBSelect.V4/DBSelect.cs:52–73,382–383` | Поиск, создание, просмотр и возврат различны. Закрытие справочника без выбора не возвращает сущность. | Внешний возврат с ACK отклоняет неразрешимый ID до изменения поля. В случае ошибки кандидата повтор выполняется в том же справочнике, а не кнопкой чтения прежнего ID в родителе. Поздний результат не заменяет нового владельца настройки. |
| `Inventory/Default/FinderTel.aspx.cs:32–74`, `Finder.aspx.cs:26–60`, F31/F32 | Выбор возвращается вызывающей форме, отмена не возвращает значения. Есть отдельные варианты только просмотра. | `EquipmentForm.FinderTel.cs` проверяет оборудование, местоположение, сотрудника и новую привязку до ACK. `Tel.Finder.cs` проверяет модель, сотрудника, тип, станцию, розетку, набор исключений и новую связь. Сбой сохраняет текущую форму и не подтверждает результат. Поздняя ошибка не переносится в другой контекст. |
| `Inventory/TerritorialEntity/TerritorialEntity_search.aspx(.cs)` и `PhoneCodeEntity_form.aspx` | Выбор территории обновляет поле, отмена не меняет его. | Родитель телефонного кода проверяет поколение, пользователя, тип и существование территории. Ошибка старого чтения больше не публикуется для новой карточки. F27 подтверждает совместимый возврат без записи в БД. |
| `Inventory/Equipment/EquipmentIns.aspx:44–55,136–141` | Тип ограничивает модель; раскрытая форма расположений возвращает ID выбора. | `EquipmentIns.LookupActions.cs` проверяет актуальность типа, расположения, родительского снимка и доступ сотрудника перед ACK. Отклонённый или отменённый результат не устанавливает ID. |
| `Inventory/Equipment/ModelEquipmentForm.aspx:33–55` | Ресурс может быть выбран, создан или открыт в отдельном справочнике. Закрытие без результата ничего не меняет. | `ModelEquipmentForm.razor.cs` оставляет совместимый протокол внешней формы. До передачи результата контролу перечитывает ресурс из справочника и проверяет модель, сотрудника, версию и предыдущее значение. Отсутствие или сбой оставляет старую привязку и поясняет, что повторить. |

## Сверка групп вызовов

| Группа | Legacy | Современная выборка и граница действия |
|---|---|---|
| Equipment (9) | `Equipment_form.aspx:45–78,159–242,280` | Тип, модель, номер, пул и документы/лица. Очистка типа изменяет зависимую модель в родителе; номер не становится связью до проверки. Для старого поля UPS используется отдельный редактор подключения; штатное расписание и UPS-команды не являются подтверждением выбора в ClaySelect. |
| EquipmentIns (9) | `EquipmentIns.aspx:44–187` | Тип и модель, владелец, документ и поставщик, расположение и ответственный, бухгалтерский документ и арендатор. Перед записью родитель перепроверяет исходные зависимости; выбор меняет только редактор. |
| Дочерние редакторы Equipment (13) | `EquipmentBuxMove_form.aspx`, `LocationEquipment_form.aspx:29–82`, `ResponsibleEquipment_form.aspx:89–159`, `SIM_form.aspx`, `InstallSoft.aspx`, `LinkUps.aspx:31–48` | Бухгалтерия (4), расположение и ответственный (2+2), SIM (2), ПО, связь UPS и список серверов. Ссылочные документы, справочники и raw-поля остаются разными путями ввода. Ветки договора из отдельных старых редакторов расположения не восстанавливались посреди выбора. |
| Tel (9), Net (3) | `Tel.aspx:34–209`, `Net.aspx:57–112` | Станция, тип, сотрудник, управляющий/отображаемый номер, заказчик, розетка, PBX-группа и оборудование. При отмене подтверждения зависимости остаются прежними (F21/D03). Net предоставляет розетку, владельца/сотрудника и заказчика, без сетевой команды при выборе. |
| Рабочее место (3), Duty (2), Modifications (1) | `LocationFact.aspx:32–51`, `duty_form.aspx:31–57`, `Modifications.aspx:30` | Расположение, сотрудник, оборудование; план и факт; сотрудник фильтра. Выбор оборудования может открыть отдельное подтверждение, но не выполняет DML из контрола. |
| NumPool (компонент секции ×4 и ёмкость), PhoneCodeEntity, ModelEquipment, PhoneTemplate, SlBl | `NumPool.aspx:35–114`, `PhoneCodeEntity_form.aspx`, `ModelEquipmentForm.aspx:33–55`, `PhoneTemplateForm.aspx`, `SlBl_form.aspx` | Ёмкость и четыре вида связи, территория, тип/ресурс, атрибут шаблона, адрес. Разные справочники и ключи, в том числе повторно используемый `NumPoolUseSection`. Смена выбора не выполняет удаление или синхронизацию списка. |

## Реестр Razor-точек

60 прямых мест, в том числе 4 демонстрационных на `SelectTest`, и 56 производственных. Секция NumPool повторяется во вкладках. Ниже зафиксированы привязки и точки возврата по строкам.

| Файл и строка | Параметры, определяющие источник, значение и callback |
|---|---|
| SelectTest.razor:25 | Items=_statuses · @bind-Value=_statusId · Options=_statusOptions |
| SelectTest.razor:39 | DataSource=EquipmentTypeSource · @bind-Value=_equipmentTypeId · SelectedItemChanged=OnEquipmentTypeChanged · Options=_equipmentTypeOptions |
| SelectTest.razor:47 | DataSource=_equipmentModelSource · @bind-Value=_equipmentModelId · Options=_equipmentModelOptions |
| SelectTest.razor:63 | DataSource=EmployeeSource · AdvancedSearch=OpenEmployeeSearchAsync · ViewItem=OpenEmployeeViewAsync · @bind-Value=_employeeId · Options=_employeeOptions |
| Reports/Modifications.razor:13 | DataSource=Employees · Options=EmployeeOptions · @bind-Value=_employeeId |
| TerritorialEntity/PhoneCodeEntityForm.razor:64 | DataSource=_territorySource · Value=@draft.TerritoryId · ValueChanged=ChangeTerritoryAsync · Options=_territoryOptions · ViewItem=OpenTerritoryAsync · AdvancedSearch=FindTerritoryAsync |
| Inv/LocationFact.razor:15 | DataSource=Locations · Options=LocationOptions · Value=_siteChoice · ValueChanged=ChangeSiteChoiceAsync · Cleared=@(() => ChangeSiteAsync(null)) |
| Inv/LocationFact.razor:19 | DataSource=Employees · Options=EmployeeOptions · Value=_responsibleId · ValueChanged=ChangeResponsibleAsync |
| Inv/LocationFact.razor:21 | DataSource=_equipmentSource · Options=_equipmentOptions · Value=_equipmentId · ValueChanged=ChooseEquipmentAsync |
| Duty/DutyEditor.razor:130 | DataSource=_engineers · Options=_plannedOptions · Value=@draft.PlannedId · ValueChanged=SetPlannedAsync |
| Duty/DutyEditor.razor:152 | DataSource=_engineers · Options=_actualOptions · Value=@draft.ActualId · ValueChanged=SetActualAsync |
| Telefon/Tel.razor:117 | DataSource=StationSource · Value=_model.StationId · ValueChanged=OnStationIdChanged · SelectedItemChanged=OnStationChangedAsync · ViewItem=StationViewItem · Options=_stationOptions |
| Telefon/Tel.razor:127 | DataSource=TypeSource · Value=_model.PhoneTypeId · ValueChanged=OnTypeIdChanged · SelectedItemChanged=OnTypeChangedAsync · Options=_typeOptions |
| Telefon/Tel.razor:232 | DataSource=EmployeeSource · Value=_model.EmployeeId · ValueChanged=OnEmployeeIdChanged · SelectedItemChanged=OnEmployeeChangedAsync · ViewItem=EmployeeViewItem · Options=_employeeOptions |
| Telefon/Tel.razor:243 | DataSource=DrivenSource · Value=_model.DrivenById · ValueChanged=OnDrivenByIdChanged · SelectedItemChanged=OnDrivenByChanged · ViewItem=PhoneViewItem · Options=_drivenOptions |
| Telefon/Tel.razor:263 | DataSource=DisplayedSource · Value=_model.DisplayedFromId · ValueChanged=OnDisplayedFromIdChanged · SelectedItemChanged=OnDisplayedFromChanged · ViewItem=PhoneViewItem · Options=_displayedOptions |
| Telefon/Tel.razor:279 | DataSource=CustomerSource · Value=_model.CustomerId · ValueChanged=OnCustomerChanged · Options=_customerOptions |
| Telefon/Tel.razor:288 | DataSource=SocketSource · Value=_model.SocketId · ValueChanged=OnSocketChanged · Options=_socketOptions |
| Telefon/Tel.razor:374 | DataSource=GroupSource · Value=_groupChoice · ValueChanged=OnGroupChoiceChanged · SelectedItemChanged=OnGroupMemberSelected · Options=_groupChoiceOptions |
| Telefon/Tel.razor:441 | DataSource=EquipmentSource · Value=_equipmentChoice · ValueChanged=OnEquipmentChoiceChanged · SelectedItemChanged=OnEquipmentSelected · AdvancedSearch=OpenEquipmentFinderAsync · Options=_equipmentChoiceOptions |
| Net/Net.razor:149 | DataSource=SocketSource · Value=_model.SocketId · ValueChanged=OnSocketChangedAsync · Options=_socketOptions |
| Net/Net.razor:205 | DataSource=EmployeeSource · Value=_model.EmployeeId · ValueChanged=OnEmployeeChangedAsync · Options=_employeeOptions |
| Net/Net.razor:220 | DataSource=CustomerSource · Value=_model.PersonCustomerId · ValueChanged=OnCustomerChanged · Options=_customerOptions |
| Telefon/NumPool.razor:55 | DataSource=_capacities · Options=_capacity · Value=header.CapacityId · ValueChanged=@(value => ChangeHeaderAsync(Draft!.Data.Header with { CapacityId = value })) |
| Telefon/NumPoolUseSection.razor:42 | DataSource=_source · Options=_selectOptions · SelectedItemChanged=AddAsync |
| Equipment/EquipmentForm.razor:187 | DataSource=WriteOffDocumentSource · @bind-Value=_model.DocumentWriteOffId · Options=_writeOffDocumentOptions |
| Equipment/EquipmentForm.razor:206 | DataSource=EquipmentTypeSource · Value=_model.EquipmentTypeId · ValueChanged=OnTypeIdChanged · SelectedItemChanged=OnTypeChanged · Cleared=OnTypeClearConfirmed · Options=_typeOptions |
| Equipment/EquipmentForm.razor:224 | DataSource=ModelSource · Value=_model.ModelId · ValueChanged=OnModelIdChanged · SelectedItemChanged=OnModelChangedAsync · ViewItem=ModelViewItem · Options=_modelOptions |
| Equipment/EquipmentForm.razor:343 | DataSource=PhoneNumberSource · Value=_phoneToAdd · ValueChanged=OnPhoneToAddChangedAsync · AdvancedSearch=OpenPhoneFinderAsync · Options=_phoneOptions |
| Equipment/EquipmentForm.razor:442 | DataSource=PhonePoolSource · @bind-Value=_model.PhonePoolId · Options=_phonePoolOptions |
| Equipment/EquipmentForm.razor:797 | DataSource=PersonSource · Value=_model.OwnerId · ValueChanged=OnOwnerChangedAsync · Options=_ownerOptions |
| Equipment/EquipmentForm.razor:806 | DataSource=PersonSource · @bind-Value=_model.TenantId · Options=_tenantOptions |
| Equipment/EquipmentForm.razor:816 | DataSource=ReceiptDocumentSource · Value=_model.DocumentReceiptOuId · ValueChanged=OnReceiptDocumentChangedAsync · Options=_receiptDocumentOptions |
| Equipment/EquipmentForm.razor:825 | DataSource=PersonSource · Value=_model.ShipperId · ValueChanged=OnShipperChanged · Options=_shipperOptions |
| Equipment/Details/EquipmentAccountingDialog.razor:32 | DataSource=OwnerSource · @bind-Value=Value.OwnerId · SelectedItemChanged=OnOwnerChanged · Options=_ownerOptions |
| Equipment/Details/EquipmentAccountingDialog.razor:52 | DataSource=TenantSource · @bind-Value=Value.TenantId · Options=_tenantOptions |
| Equipment/Details/EquipmentAccountingDialog.razor:73 | DataSource=ReceiptSource · @bind-Value=Value.ReceiptDocumentId · Options=_documentOptions |
| Equipment/Details/EquipmentAccountingDialog.razor:90 | DataSource=WriteOffSource · @bind-Value=Value.WriteOffDocumentId · Options=_documentOptions |
| Equipment/PhoneTemplateForm.razor:64 | Items=_templateAttributeTypes · Value=_templateAttributeType · ValueChanged=SelectTemplateAttributeAsync · Options=TemplateAttributeOptions |
| Equipment/SlBlForm.razor:51 | DataSource=_source · Options=AddressOptions · Value=@_address · ValueChanged=ChangeAddressAsync |
| Equipment/Details/EquipmentLocationDialog.razor:28 | DataSource=LocationSource · @bind-Value=LocationId · SelectedItemChanged=OnLocationChangedAsync · Options=_locationOptions |
| Equipment/Details/EquipmentLocationDialog.razor:59 | DataSource=EmployeeSource · ViewItem=EmployeeViewItem · @bind-Value=EmployeeId · Options=_employeeOptions |
| Equipment/Details/EquipmentUpsLinkDialog.razor:18 | DataSource=UpsSource · @bind-Value=Value · Options=_upsOptions |
| Equipment/Details/EquipmentSimDialog.razor:43 | DataSource=ContractSource · @bind-Value=ContractId · SelectedItemChanged=OnContractChanged · Options=_contractOptions |
| Equipment/Details/EquipmentSimDialog.razor:54 | DataSource=PersonalDataSource · @bind-Value=PersonalDataPersonId · SelectedItemChanged=OnPersonalDataChanged · Options=_personOptions |
| Equipment/ModelEquipmentForm.razor:73 | DataSource=EquipmentTypeSource · Value=_equipmentTypeId · ValueChanged=OnEquipmentTypeIdChanged · SelectedItemChanged=OnEquipmentTypeChanged · Options=_typeOptions |
| Equipment/ModelEquipmentForm.razor:96 | DataSource=ResourceSource · @bind-Value=_model.ResourceId · AdvancedSearch=ResourceAdvancedSearch · CreateItem=ResourceCreateItem · ViewItem=ResourceViewItem · Options=_resourceOptions |
| Equipment/Details/EquipmentResponsibleDialog.razor:37 | DataSource=ResponsibleEmployeeSource · ViewItem=EmployeeViewItem · Value=EmployeeId · ValueChanged=ChangeEmployeeId · SelectedItemChanged=ResolveEmployeeNotice · Options=_employeeOptions |
| Equipment/Details/EquipmentResponsibleDialog.razor:74 | DataSource=LocationSource · @bind-Value=LocationId · Options=_locationOptions |
| Equipment/Details/EquipmentUpsDialog.razor:39 | DataSource=ServerSource · @bind-Value=_serverToAdd · Options=_serverOptions |
| Equipment/EquipmentIns.razor:94 | DataSource=EquipmentTypeSource · Value=_model.EquipmentTypeId · ValueChanged=OnTypeIdChanged · SelectedItemChanged=OnTypeChanged · Options=_typeOptions |
| Equipment/EquipmentIns.razor:111 | DataSource=ModelSource · Value=_model.ModelId · ValueChanged=OnModelIdChanged · SelectedItemChanged=OnModelChangedAsync · AdvancedSearch=ModelAdvancedSearch · ViewItem=ModelViewItem · Options=_modelOptions |
| Equipment/EquipmentIns.razor:167 | DataSource=PersonSource · Value=_model.OwnerId · ValueChanged=OnOwnerChangedAsync · Options=_ownerOptions |
| Equipment/EquipmentIns.razor:179 | DataSource=ReceiptDocumentSource · Value=_model.DocumentReceiptOuId · ValueChanged=OnReceiptDocumentChangedAsync · Options=_documentOptions |
| Equipment/EquipmentIns.razor:191 | DataSource=PersonSource · Value=_model.ShipperId · ValueChanged=OnShipperChanged · Options=_personOptions |
| Equipment/EquipmentIns.razor:204 | DataSource=LocationSource · Value=_model.LocationId · ValueChanged=OnLocationChanged · AdvancedSearch=LocationAdvancedSearch · ViewItem=LocationViewItem · Options=_locationOptions |
| Equipment/EquipmentIns.razor:224 | DataSource=EmployeeSource · ViewItem=EmployeeViewItem · @bind-Value=_model.EmployeeId · Options=_responsibleOptions |
| Equipment/EquipmentIns.razor:258 | DataSource=AccountingDocumentSource · @bind-Value=_model.AccountingDocumentId · Options=_accountingDocumentOptions |
| Equipment/EquipmentIns.razor:269 | DataSource=TenantSource · @bind-Value=_model.TenantId · Options=_tenantOptions |
| Equipment/Details/EquipmentSoftwareDialog.razor:31 | DataSource=SoftwareSource · @bind-Value=Value.SoftwareId · SelectedItemChanged=OnSoftwareChanged · Options=_softwareOptions |

Тесты следовали за сверкой. Воспроизведены обе ошибки popup, недоступный повтор разрешения только для чтения, неправильный retry внешнего результата и пять сетевых отказов реальных источников. Проверены отмена и успешный возврат внешнего ресурса, отсутствие строки, поздний результат и SQL-отказ. Браузер и живая БД не запускались. Схема, запросы и команды записи не менялись.
