# Legacy Inventory — проверки перед сохранением

Снимок исходников: 12a6efae7eb310adec06a57f6d80b8d9e76985b4. Пути ниже относительны к Inventory в Kesco.App.Web.V4.Inventory. Каталог фиксирует явные ветки в коде формы. Выход без записи может означать ошибку, отсутствие изменений, ожидание подтверждения или сбой. Различайте эти случаи по условиям и обработчику. Правила внутри SQL-процедур и общих базовых классов этим просмотром не подтверждаются.

## default

Отдельная предзаписная проверка в файле формы не найдена.

## Default/Finder

Отдельная предзаписная проверка в файле формы не найдена.

## Default/FinderTel

Отдельная предзаписная проверка в файле формы не найдена.

## Default/Grid

Отдельная предзаписная проверка в файле формы не найдена.

## Default/Print

Отдельная предзаписная проверка в файле формы не найдена.

## Duty/duty_form

- "Duty/duty_form.aspx.cs":438 · "Save" — if (DutyT.IsNew). "return;".
- "Duty/duty_form.aspx.cs":448 · "Save" — if (!DutyT.CanClosed). "return;".
- "Duty/duty_form.aspx.cs":469 · "ValidateFactDuty" — if (DutyT.ClosedType==ВариантыЗакрытияДежурства.НиктоНеДежурил && chClose.Value!="1"). "return false;".
- "Duty/duty_form.aspx.cs":475 · "ValidateFactDuty" — if (string.IsNullOrEmpty(rdConfirmType1.Value) && string.IsNullOrEmpty(rdConfirmType2.Value) && string.IsNullOrEmpty(rdConfirmType3.Value)). "return false;".
- "Duty/duty_form.aspx.cs":482 · "ValidateFactDuty" — if (DutyT.ClosedType == ВариантыЗакрытияДежурства.ДежурилДругойСотрудник && !DutyT.EmployeeIdFact.HasValue). "return false;".
- "Duty/duty_form.aspx.cs":489 · "ValidateFactDuty" — if (chDayOff.Value=="1" && (!DutyT.DateOff.HasValue \|\| DutyT.DateOff.Value==DateTime.MinValue)). "return false;".
- "Duty/duty_form.aspx.cs":497 · "ValidateFactDuty" — if (DutyT.DateOff.HasValue && DutyT.DateOff.Value != DateTime.MinValue && DutyT.DateOff.Value <= DutyT.DutyDate). "return false;".
- "Duty/duty_form.aspx.cs":511 · "ValidateNewDuty" — if (string.IsNullOrEmpty(baseDate.Value)). "return false;".
- "Duty/duty_form.aspx.cs":518 · "ValidateNewDuty" — if (string.IsNullOrEmpty(dbsDutyEng.Value)). "return false;".

## Equipment/AdditionalService_form

Обязательность в разметке: "efAdditionalServiceCellOperator" (Equipment/AdditionalService_form.aspx:64). Серверные проверки перечислены ниже при наличии.

- "Equipment/AdditionalService_form.aspx.cs":273 · "SaveData" — исключение (DetailedException e). "return;".
- "Equipment/AdditionalService_form.aspx.cs":298 · "BeforeSaveData" — if (!ValidateInput(out List<string> validList)). "return false;".
- "Equipment/AdditionalService_form.aspx.cs":304 · "BeforeSaveData" — if (!Serv.IsModified && needCloseForm). "return false;".
- "Equipment/AdditionalService_form.aspx.cs":316 · "ValidateInput" — if (efDateFrom.Value.IsNullEmptyOrZero() && efDateFromPlan.Value.IsNullEmptyOrZero()). "errors.Add("Необходимо указать дату подключения или планируемую дату подключения услуги!")".
- "Equipment/AdditionalService_form.aspx.cs":319 · "ValidateInput" — if (!efDateTo.Value.IsNullEmptyOrZero() && efDateFrom.ValueDate > efDateTo.ValueDate). "errors.Add("Дата подключения услуги не может быть больше даты ее отключения!")".
- "Equipment/AdditionalService_form.aspx.cs":322 · "ValidateInput" — if (!efDateToPlan.Value.IsNullEmptyOrZero() && efDateFromPlan.ValueDate > efDateToPlan.ValueDate). "errors.Add("Планируемая дата подключения услуги не может быть больше планирумой даты ее отключения!")".
- "Equipment/AdditionalService_form.aspx.cs":326 · "ValidateInput" — if (!efDateFrom.Value.IsNullEmptyOrZero() && efDateFrom.ValueDate > DateTime.Now.Date \|\| !efDateTo.Value.IsNullEmptyOrZero() && efDateTo.ValueDate > DateTime.Now.Date). "errors.Add("Дата подключения или отключения услуги не может быть в будущем!")".
- "Equipment/AdditionalService_form.aspx.cs":330 · "ValidateInput" — if (!efDateFromPlan.Value.IsNullEmptyOrZero() && efDateFromPlan.ValueDate <= DateTime.Now.Date \|\| !efDateToPlan.Value.IsNullEmptyOrZero() && efDateToPlan.ValueDate <= DateTime.Now.Date). "errors.Add("Планируемая дата подключения или отключения услуги не может быть сегодня или в прошлом!")".
- "Equipment/AdditionalService_form.aspx.cs":334 · "ValidateInput" — if (string.IsNullOrWhiteSpace(dbsSimTypeService.Value) && string.IsNullOrWhiteSpace(efAdditionalServiceCellOperator.Value)). "errors.Add("Не указан тип услуги!")".

## Equipment/Computer_form

- "Equipment/Computer_form.aspx.cs":577 · "SaveData" — исключение (DetailedException e). "return;".
- "Equipment/Computer_form.aspx.cs":673 · "BeforeSaveData" — if (!ValidateInput(out List<string> validList)). "return false;".
- "Equipment/Computer_form.aspx.cs":679 · "BeforeSaveData" — if (!Comp.IsModified && needCloseForm). "return false;".
- "Equipment/Computer_form.aspx.cs":691 · "ValidateInput" — if (!string.IsNullOrEmpty(dbsConf1.Value) && string.IsNullOrEmpty(efDateConf1.Value)). "errors.Add("Необходимо указать дату Стандартной конфигурации 1!")".
- "Equipment/Computer_form.aspx.cs":694 · "ValidateInput" — if (!string.IsNullOrEmpty(dbsConf2.Value) && string.IsNullOrEmpty(efDateConf2.Value)). "errors.Add("Необходимо указать дату Стандартной конфигурации 2!")".
- "Equipment/Computer_form.aspx.cs":698 · "ValidateInput" — if (string.IsNullOrEmpty(dbsConf1.Value) && (!string.IsNullOrEmpty(efDateConf1.Value) \|\| !string.IsNullOrEmpty(dbsConf2.Value))). "errors.Add("Необходимо указать Стандартную конфигурации 1!")".
- "Equipment/Computer_form.aspx.cs":701 · "ValidateInput" — if (string.IsNullOrEmpty(dbsConf2.Value) && !string.IsNullOrEmpty(efDateConf2.Value)). "errors.Add("Необходимо указать Стандартную конфигурации 2!")".
- "Equipment/Computer_form.aspx.cs":704 · "ValidateInput" — if (!string.IsNullOrEmpty(efDateConf1.Value) && efDateConf1.ValueDate > DateTime.Today). "errors.Add("Дата Стандартной конфигурации 1 не может быть больше текущей!")".
- "Equipment/Computer_form.aspx.cs":707 · "ValidateInput" — if (!string.IsNullOrEmpty(efDateConf2.Value) && efDateConf2.ValueDate > DateTime.Today). "errors.Add("Дата Стандартной конфигурации 2 не может быть больше текущей!")".

## Equipment/Equipment_form

Обязательность в разметке: "dbsType" (Equipment/Equipment_form.aspx:57). Серверные проверки перечислены ниже при наличии.

- "Equipment/Equipment_form.aspx.cs":1992 · "DeleteSim" — if (sim == null \|\| sim.Unavailable). "return;".
- "Equipment/Equipment_form.aspx.cs":2002 · "DeleteSim" — исключение (DetailedException e). "return;".
- "Equipment/Equipment_form.aspx.cs":2018 · "DeleteAccounting" — исключение (DetailedException e). "return;".
- "Equipment/Equipment_form.aspx.cs":2341 · "SaveData" — if (!BeforeSaveData(needCloseForm)). "return;".
- "Equipment/Equipment_form.aspx.cs":2355 · "SaveEquipment" — исключение (DetailedException e). "return;".
- "Equipment/Equipment_form.aspx.cs":2380 · "BeforeSaveData" — if (!EQ.ValidateTypeConfig(out validList)). "return false;".
- "Equipment/Equipment_form.aspx.cs":2386 · "BeforeSaveData" — if (EQ.ObjType.ExistMacAddress > 0 && !EQ.ValidateMACConfig(out validList)). "return false;".
- "Equipment/Equipment_form.aspx.cs":2758 · "ValidatePhoneConfig" — if (EQ.IsModified). "errors.Add("Данные на форме были изменены, сохраните оборудование перед просмотром конфигурации.")".
- "Equipment/Equipment_form.aspx.cs":2763 · "ValidatePhoneConfig" — if (string.IsNullOrEmpty(EQ.MacAddress)). "errors.Add(Resources.ResxEquipment.GetString("msgNoDataField") + " - " + Resx.GetString(""))".
- "Equipment/Equipment_form.aspx.cs":2766 · "ValidatePhoneConfig" — if (EQ.PhonePoolId < 1). "errors.Add(Resources.ResxEquipment.GetString("Equipment_Phone_No_Change_Pool_Phone"))".
- "Equipment/Equipment_form.aspx.cs":2769 · "ValidatePhoneConfig" — if (string.IsNullOrEmpty(EQ.Model.PhoneTemplate)). "errors.Add(Resources.ResxEquipment.GetString("Equipment_Phone_No_Template_Config"))".

## Equipment/EquipmentBuxMove_form

- "Equipment/EquipmentBuxMove_form.aspx.cs":313 · "SaveData" — исключение (DetailedException e). "return;".
- "Equipment/EquipmentBuxMove_form.aspx.cs":338 · "BeforeSaveData" — if (!ValidateInput(out List<string> validList)). "return false;".
- "Equipment/EquipmentBuxMove_form.aspx.cs":344 · "BeforeSaveData" — if (!Buh.IsModified && needCloseForm). "return false;".
- "Equipment/EquipmentBuxMove_form.aspx.cs":356 · "ValidateInput" — if (string.IsNullOrEmpty(dbsPersonBuh.Value)). "errors.Add("Необходимо указать владельца оборудования!")".
- "Equipment/EquipmentBuxMove_form.aspx.cs":360 · "ValidateInput" — if (string.IsNullOrEmpty(rdBuhEquipmentTypeMaterial.Value) && string.IsNullOrEmpty(rdBuhEquipmentTypeOS.Value)). "errors.Add("Необходимо указать, как приняли оборудование к бух.учету: как материал или как основное средство!")".
- "Equipment/EquipmentBuxMove_form.aspx.cs":364 · "ValidateInput" — if (rdBuhEquipmentTypeOS.Value == ((int)ТипыМатериаловВБухгалтерии.ОсновноеСредство).ToString() && string.IsNullOrEmpty(efInvNumber.Value)). "errors.Add("Необходимо указать инвентарный номер!")".
- "Equipment/EquipmentBuxMove_form.aspx.cs":367 · "ValidateInput" — if (string.IsNullOrEmpty(efDateFrom.Value)). "errors.Add("Необходимо указать дату поступления!")".
- "Equipment/EquipmentBuxMove_form.aspx.cs":377 · "ValidateDocumentWriteOff" — if (string.IsNullOrEmpty(dbsDocumentWriteOff.Value)). "return;".
- "Equipment/EquipmentBuxMove_form.aspx.cs":383 · "ValidateDocumentWriteOff" — if (d == null \|\| d.Unavailable). "errors.Add("Невозможно списать оборудование с бух.учета документом, который Вам не доступен")".
- "Equipment/EquipmentBuxMove_form.aspx.cs":384 · "ValidateDocumentWriteOff" — if (d == null \|\| d.Unavailable). "return;".

## Equipment/EquipmentIns

Обязательность в разметке: "efDateFrom" (Equipment/EquipmentIns.aspx:30), "efDateFromTime" (Equipment/EquipmentIns.aspx:33), "dbsType" (Equipment/EquipmentIns.aspx:44), "dbsModel" (Equipment/EquipmentIns.aspx:55), "dbsOwner" (Equipment/EquipmentIns.aspx:109), "dbsLocation" (Equipment/EquipmentIns.aspx:136). Серверные проверки перечислены ниже при наличии.

- "Equipment/EquipmentIns.aspx.cs":479 · "SaveData" — исключение (DetailedException e). "return;".
- "Equipment/EquipmentIns.aspx.cs":511 · "BeforeSaveData" — if (!ValidateInput(out List<string> validList)). "return false;".
- "Equipment/EquipmentIns.aspx.cs":517 · "BeforeSaveData" — if (!EQ.IsModified && needCloseForm). "return false;".
- "Equipment/EquipmentIns.aspx.cs":535 · "ValidateInput" — if (string.IsNullOrEmpty(dbsType.Value)). "errors.Add("Необходимо указать тип оборудования!")".
- "Equipment/EquipmentIns.aspx.cs":538 · "ValidateInput" — if (string.IsNullOrEmpty(dbsModel.Value)). "errors.Add("Необходимо указать модель оборудования!")".
- "Equipment/EquipmentIns.aspx.cs":542 · "ValidateInput" — if (EQ.ObjType != null && EQ.ObjType.IsSnRequired > 0 && string.IsNullOrEmpty(efSN.Value)). "errors.Add("Необходимо указать серийный номер!")".
- "Equipment/EquipmentIns.aspx.cs":546 · "ValidateInput" — if (string.IsNullOrEmpty(dbsOwner.Value)). "errors.Add("Необходимо указать владельца оборудования!")".
- "Equipment/EquipmentIns.aspx.cs":550 · "ValidateInput" — if (string.IsNullOrEmpty(dbsLocation.Value)). "errors.Add("Необходимо указать где будет располагаться оборудование!")".
- "Equipment/EquipmentIns.aspx.cs":553 · "ValidateInput" — if (!string.IsNullOrEmpty(dbsLocation.Value) && dbsLocation.ValueInt == (int)Расположения.На_Руках && string.IsNullOrEmpty(dbsResponsible.Value)). "errors.Add("Оборудование не может распологаться на руках, т.к. оно ещё не выдано сотруднику!")".

## Equipment/EquipmentLogin_form

Обязательность в разметке: "efLogin" (Equipment/EquipmentLogin_form.aspx:39), "efPassword" (Equipment/EquipmentLogin_form.aspx:47). Серверные проверки перечислены ниже при наличии.

- "Equipment/EquipmentLogin_form.aspx.cs":203 · "DeleteData" — исключение (DetailedException e). "return;".
- "Equipment/EquipmentLogin_form.aspx.cs":214 · "SaveData" — if (!BeforeSaveData(needCloseForm)). "return;".
- "Equipment/EquipmentLogin_form.aspx.cs":228 · "SaveEqupmentLogin" — исключение (DetailedException e). "return;".
- "Equipment/EquipmentLogin_form.aspx.cs":264 · "BeforeSaveData" — if (!ValidateInput(out validList)). "return false;".
- "Equipment/EquipmentLogin_form.aspx.cs":271 · "BeforeSaveData" — if (!EQL.IsModified && needCloseForm). "return false;".

## Equipment/InstallSoft

- "Equipment/InstallSoft.aspx.cs":189 · "SaveData" — исключение (DetailedException e). "return;".
- "Equipment/InstallSoft.aspx.cs":214 · "BeforeSaveData" — if (!ValidateInput(out List<string> validList)). "return false;".
- "Equipment/InstallSoft.aspx.cs":220 · "BeforeSaveData" — if (!Soft.IsModified && needCloseForm). "return false;".
- "Equipment/InstallSoft.aspx.cs":232 · "ValidateInput" — if (efDateFrom.Value.IsNullEmptyOrZero()). "errors.Add("Необходимо указать дату установки ПО!")".
- "Equipment/InstallSoft.aspx.cs":235 · "ValidateInput" — if (efDateFrom.Value.IsNullEmptyOrZero()). "errors.Add("Необходимо указать какое ПО установлено!")".
- "Equipment/InstallSoft.aspx.cs":238 · "ValidateInput" — if (efDistribution.Value.IsNullEmptyOrZero()). "errors.Add("Необходимо указать где находится дистрибутив!")".
- "Equipment/InstallSoft.aspx.cs":243 · "ValidateInput" — if (!Soft.IsNew) → if (!efDateFrom.Value.IsNullEmptyOrZero() && efDateTo.Value.IsNullEmptyOrZero() && efDateFrom.ValueDate > efDateTo.ValueDate). "errors.Add("Дата установки ПО не может быть больше даты его деинсталляции!")".

## Equipment/LinkUps

Обязательность в разметке: "dbsEquipment" (Equipment/LinkUps.aspx:48), "dpTestDate" (Equipment/LinkUps.aspx:75), "tpTestTime" (Equipment/LinkUps.aspx:78). Серверные проверки перечислены ниже при наличии.

- "Equipment/LinkUps.aspx.cs":504 · "ConfirmServerParams" — if (!dbsEquipment.Validation()). "return;".
- "Equipment/LinkUps.aspx.cs":666 · "ConfirmTestParams" — if (!dpTestDate.Validation()). "return;".

## Equipment/LocationEquipment_form

- "Equipment/LocationEquipment_form.aspx.cs":515 · "BeforeSaveData" — if (EditState == EditStateEnum.ВыбираемНовоеРасположение) → if (string.IsNullOrEmpty(efDateFrom.Value)). "return false;".
- "Equipment/LocationEquipment_form.aspx.cs":521 · "BeforeSaveData" — if (EditState == EditStateEnum.ВыбираемНовоеРасположение) → if (string.IsNullOrEmpty(efTimeFrom.Value)). "return false;".
- "Equipment/LocationEquipment_form.aspx.cs":527 · "BeforeSaveData" — if (EditState == EditStateEnum.ВыбираемНовоеРасположение) → if (string.IsNullOrEmpty(efLocation.Value)). "return false;".
- "Equipment/LocationEquipment_form.aspx.cs":535 · "BeforeSaveData" — if (EditState == EditStateEnum.ВыбираемНовоеРасположение) → if (!locEq.Unavailable && locEq.LocationId == LocEq.LocationId). "return false;".
- "Equipment/LocationEquipment_form.aspx.cs":544 · "BeforeSaveData" — if (efCheckReturn.Checked) → if (string.IsNullOrEmpty(efDateReturn.Value)). "return false;".
- "Equipment/LocationEquipment_form.aspx.cs":551 · "BeforeSaveData" — if (efCheckReturn.Checked) → иначе для (string.IsNullOrEmpty(efDateReturn.Value)) → if (efDateReturn.ValueDate.Value < efDateFrom.ValueDate.Value). "return false;".
- "Equipment/LocationEquipment_form.aspx.cs":557 · "BeforeSaveData" — if (efCheckReturn.Checked) → иначе для (string.IsNullOrEmpty(efDateReturn.Value)) → if (efDateReturn.ValueDate.Value > DateNowUtc.AddMonths(3)). "return false;".

## Equipment/ModelEquipmentForm

Обязательность в разметке: "efTypeEq" (Equipment/ModelEquipmentForm.aspx:33), "efModelName" (Equipment/ModelEquipmentForm.aspx:46). Серверные проверки перечислены ниже при наличии.

- "Equipment/ModelEquipmentForm.aspx.cs":353 · "SaveData" — if (!BeforeSaveData(needCloseForm)). "return;".
- "Equipment/ModelEquipmentForm.aspx.cs":367 · "SaveData" — if (!isNew) → if (eqpms > 0). "return;".
- "Equipment/ModelEquipmentForm.aspx.cs":399 · "SaveModel" — исключение (DetailedException e). "return;".
- "Equipment/ModelEquipmentForm.aspx.cs":415 · "BeforeSaveData" — if (!ValidateInput(out validList)). "return false;".
- "Equipment/ModelEquipmentForm.aspx.cs":421 · "BeforeSaveData" — if (efPN.NtfValid). "return false;".
- "Equipment/ModelEquipmentForm.aspx.cs":427 · "BeforeSaveData" — if (!ModelEq.IsModified && needCloseForm). "return false;".
- "Equipment/ModelEquipmentForm.aspx.cs":441 · "ValidateInput" — if (efTypeEq.Value.IsNullEmptyOrZero()). "errors.Add(Resx.GetString("ModelEquipmentForm_Msg_EqTypeRequired"))".
- "Equipment/ModelEquipmentForm.aspx.cs":444 · "ValidateInput" — if (efModelName.Value.IsNullEmptyOrZero()). "errors.Add(Resx.GetString("ModelEquipmentForm_Msg_ModelNameRequired"))".

## Equipment/PhonePoolAtribute_form

- "Equipment/PhonePoolAtribute_form.aspx.cs":163 · "ProcessCommand" — case "SaveAndClose": case "Save": → if (!BeforeSaveData(needCloseForm)). "return;".
- "Equipment/PhonePoolAtribute_form.aspx.cs":184 · "BeforeSaveData" — if (!PoolAttribute.IsModified && needCloseForm). "return false;".
- "Equipment/PhonePoolAtribute_form.aspx.cs":227 · "SaveData" — исключение (DetailedException e). "return;".
- "Equipment/PhonePoolAtribute_form.aspx.cs":246 · "DeleteData" — исключение (DetailedException e). "return;".

## Equipment/PhoneTemplateForm

- "Equipment/PhoneTemplateForm.aspx.cs":202 · "SaveData" — if (check && !CheckBeforeSave(needCloseForm)). "return;".
- "Equipment/PhoneTemplateForm.aspx.cs":204 · "SaveData" — if (!BeforeSaveData(needCloseForm)). "return;".
- "Equipment/PhoneTemplateForm.aspx.cs":215 · "SaveData" — исключение (Exception e). "return;".
- "Equipment/PhoneTemplateForm.aspx.cs":237 · "CheckBeforeSave" — if (!m.Unavailable && !string.IsNullOrWhiteSpace(m.PhoneTemplate) && string.IsNullOrWhiteSpace(ModelEq.PhoneTemplate)). "return false;".
- "Equipment/PhoneTemplateForm.aspx.cs":253 · "BeforeSaveData" — if (!ModelEq.IsModified && needCloseForm). "return false;".

## Equipment/PingHost

Отдельная предзаписная проверка в файле формы не найдена.

## Equipment/ResponsibleEquipment_form

- "Equipment/ResponsibleEquipment_form.aspx.cs":624 · "BeforeSaveData" — if (EditState == EditStateEnum.ВыбираемНовогоОтветственного) → if (string.IsNullOrEmpty(efEmployee.Value)). "return false;".
- "Equipment/ResponsibleEquipment_form.aspx.cs":629 · "BeforeSaveData" — if (EditState == EditStateEnum.ВыбираемНовогоОтветственного) → if (string.IsNullOrEmpty(efDateFrom.Value)). "return false;".
- "Equipment/ResponsibleEquipment_form.aspx.cs":635 · "BeforeSaveData" — if (EditState == EditStateEnum.ВыбираемНовогоОтветственного) → if (string.IsNullOrEmpty(efTimeFrom.Value)). "return false;".
- "Equipment/ResponsibleEquipment_form.aspx.cs":643 · "BeforeSaveData" — иначе для (EditState == EditStateEnum.ВыбираемНовогоОтветственного) → if (EditState == EditStateEnum.ИзымаемУСтарого) → if (string.IsNullOrEmpty(efDateTo.Value)). "return false;".
- "Equipment/ResponsibleEquipment_form.aspx.cs":649 · "BeforeSaveData" — иначе для (EditState == EditStateEnum.ВыбираемНовогоОтветственного) → if (EditState == EditStateEnum.ИзымаемУСтарого) → if (string.IsNullOrEmpty(efTimeTo.Value)). "return false;".
- "Equipment/ResponsibleEquipment_form.aspx.cs":655 · "BeforeSaveData" — иначе для (EditState == EditStateEnum.ВыбираемНовогоОтветственного) → if (EditState == EditStateEnum.ИзымаемУСтарого) → if (!string.IsNullOrEmpty(efEmployee.Value) && string.IsNullOrEmpty(efDateFrom.Value)). "return false;".
- "Equipment/ResponsibleEquipment_form.aspx.cs":660 · "BeforeSaveData" — иначе для (EditState == EditStateEnum.ВыбираемНовогоОтветственного) → if (EditState == EditStateEnum.ИзымаемУСтарого) → if (!string.IsNullOrEmpty(efEmployee.Value) && string.IsNullOrEmpty(efTimeFrom.Value)). "return false;".
- "Equipment/ResponsibleEquipment_form.aspx.cs":670 · "BeforeSaveData" — иначе для (EditState == EditStateEnum.ВыбираемНовогоОтветственного) → if (EditState == EditStateEnum.ИзымаемУСтарого) → if (!respEq.Unavailable && respEq.EmployeeId == efEmployee.ValueInt && (!respEq.DateTo.HasValue \|\| respEq.DateTo.Value == DateTime.MinValue)). "return false;".
- "Equipment/ResponsibleEquipment_form.aspx.cs":679 · "BeforeSaveData" — if (efCheckReturn.Checked) → if (string.IsNullOrEmpty(efDateReturn.Value)). "return false;".
- "Equipment/ResponsibleEquipment_form.aspx.cs":688 · "BeforeSaveData" — if (efCheckReturn.Checked) → иначе для (string.IsNullOrEmpty(efDateReturn.Value)) → if (EditState != EditStateEnum.РедактируемСтарого && efDateReturn.ValueDate.Value < efDateFrom.ValueDate.Value \|\| EditState == EditStateEnum.РедактируемСтарого && efDateReturn.ValueDate.Value < RespEq.DateFrom). "return false;".
- "Equipment/ResponsibleEquipment_form.aspx.cs":694 · "BeforeSaveData" — if (efCheckReturn.Checked) → иначе для (string.IsNullOrEmpty(efDateReturn.Value)) → if (efDateReturn.ValueDate.Value > DateNowUtc.AddMonths(3)). "return false;".

## Equipment/SIM_FMTN

- "Equipment/SIM_FMTN.aspx.cs":186 · "DeleteData" — исключение (DetailedException e). "return;".
- "Equipment/SIM_FMTN.aspx.cs":211 · "SaveData" — исключение (DetailedException e). "return;".
- "Equipment/SIM_FMTN.aspx.cs":238 · "BeforeSaveData" — if (!ValidateInput(out List<string> validList)). "return false;".
- "Equipment/SIM_FMTN.aspx.cs":244 · "BeforeSaveData" — if (!Sim.IsModified && needCloseForm). "return false;".
- "Equipment/SIM_FMTN.aspx.cs":256 · "ValidateInput" — if (efPrefix.Value.IsNullEmptyOrZero()). "errors.Add("Необходимо указать префикс FMTN!")".

## Equipment/SIM_form

- "Equipment/SIM_form.aspx.cs":420 · "DeleteData" — исключение (DetailedException e). "return;".
- "Equipment/SIM_form.aspx.cs":493 · "SaveData" — исключение (DetailedException e). "return;".
- "Equipment/SIM_form.aspx.cs":519 · "BeforeSaveData" — if (!ValidateInput(out validList)). "return false;".
- "Equipment/SIM_form.aspx.cs":525 · "BeforeSaveData" — if (!Sim.IsModified && needCloseForm). "return false;".
- "Equipment/SIM_form.aspx.cs":563 · "ValidateInput" — if (efNumber.Value.IsNullEmptyOrZero()). "errors.Add("Необходимо указать номер телефона!")".
- "Equipment/SIM_form.aspx.cs":566 · "ValidateInput" — if (efDateFrom.Value.IsNullEmptyOrZero() && !Sim.DateFromLocal.HasValue). "errors.Add("Необходимо указать дату От (дата и время закрепления телефонного номера за sim-картой)!")".
- "Equipment/SIM_form.aspx.cs":569 · "ValidateInput" — if (dbsContract.Value.IsNullEmptyOrZero()). "errors.Add("Необходимо указать договор связи!")".

## Equipment/SlBl_form

Обязательность в разметке: "efAddress" (Equipment/SlBl_form.aspx:24). Серверные проверки перечислены ниже при наличии.

- "Equipment/SlBl_form.aspx.cs":136 · "SaveData" — if (efAddress.Value.Length == 0). "return;".
- "Equipment/SlBl_form.aspx.cs":143 · "SaveData" — if (rdListType0.Value.Length == 0 && rdListType1.Value.Length == 0). "return;".
- "Equipment/SlBl_form.aspx.cs":150 · "SaveData" — if (confirm). "return;".

## Equipment/Soft_form

Обязательность в разметке: "dbsTypeLicenseSoft" (Equipment/Soft_form.aspx:29), "efLicensee" (Equipment/Soft_form.aspx:37), "efDateFrom" (Equipment/Soft_form.aspx:69), "efDateTo" (Equipment/Soft_form.aspx:77). Серверные проверки перечислены ниже при наличии.

- "Equipment/Soft_form.aspx.cs":259 · "SaveData" — исключение (DetailedException e). "return;".
- "Equipment/Soft_form.aspx.cs":284 · "BeforeSaveData" — if (!ValidateInput(out List<string> validList)). "return false;".
- "Equipment/Soft_form.aspx.cs":290 · "BeforeSaveData" — if (!Lic.IsModified && needCloseForm). "return false;".
- "Equipment/Soft_form.aspx.cs":303 · "ValidateInput" — if (string.IsNullOrEmpty(dbsTypeLicenseSoft.Value)). "errors.Add("Необходимо указать тип лицензирования!")".
- "Equipment/Soft_form.aspx.cs":310 · "ValidateInput" — if (string.IsNullOrEmpty(efLicensee.Value) && _type.Resale == 0). "errors.Add("Необходимо указать номер лицензиата!")".
- "Equipment/Soft_form.aspx.cs":315 · "ValidateInput" — if (_type.Temporary != 0) → if (string.IsNullOrEmpty(efDateFrom.Value)). "errors.Add("Необходимо указать дату начала действия лицензии!")".
- "Equipment/Soft_form.aspx.cs":318 · "ValidateInput" — if (_type.Temporary != 0) → if (string.IsNullOrEmpty(efDateTo.Value)). "errors.Add("Необходимо указать дату окончания действия лицензии!")".
- "Equipment/Soft_form.aspx.cs":323 · "ValidateInput" — if (_type.Temporary != 0) → if (!string.IsNullOrEmpty(efDateFrom.Value) && !string.IsNullOrEmpty(efDateTo.Value) && efDateFrom.ValueDate > efDateTo.ValueDate). "errors.Add("Дата начала действия лицензии не бужет быть больше даты ее окончания!")".
- "Equipment/Soft_form.aspx.cs":328 · "ValidateInput" — if (string.IsNullOrEmpty(efCntSever.Value)). "errors.Add("Необходимо указать количество серверов!")".
- "Equipment/Soft_form.aspx.cs":331 · "ValidateInput" — if (string.IsNullOrEmpty(efCntClient.Value) \|\| efCntClient.ValueInt == 0). "errors.Add("Необходимо указать количество клиентов!")".

## Inv/LocationFact

Обязательность в разметке: "dbsLocation" (Inv/LocationFact.aspx:32). Серверные проверки перечислены ниже при наличии.

- LocationFact.aspx.cs:99–107. Команда ConfirmEq пропускает запись при equipmentId равном null или 0. Для положительного сценария должны быть доступны разобранный ID и выбранное место проведения инвентаризации.
- LocationFact.aspx.cs:587–634. При записи с перемещением оба действия выполняются в одной транзакции. Неудачное перемещение показывает LocationFact_errRelocation и останавливает INSERT факта.
- "Inv/LocationFact.aspx.cs":616 · "ConfirmEq" — if (withRelocation) → исключение (Exception e). "return;".

## Maintenance

- Maintenance.aspx.cs:55–65. Команда Finish разбирает идентификатор работы и вызывает FinishMaintenance.
- Maintenance.aspx.cs:271–287. FinishMaintenance передаёт ключ в штатный INSERT. Локальной проверки допустимости ключа перед INSERT не найдено. Ошибка записи логируется и пробрасывается.

## Net/Net

Обязательность в разметке: "efPerson" (Net/Net.aspx:112). Серверные проверки перечислены ниже при наличии.

- "Net/Net.aspx.cs":540 · "SaveData" — if (!BeforeSaveData(needCloseForm)). "return;".
- "Net/Net.aspx.cs":619 · "SaveData" — исключение (DetailedException e). "return;".
- "Net/Net.aspx.cs":635 · "BeforeSaveData" — if (!ValidateInput(out validList)). "return false;".
- "Net/Net.aspx.cs":641 · "BeforeSaveData" — if (!net.IsModified && needCloseForm). "return false;".
- "Net/Net.aspx.cs":656 · "ValidateInput" — if (efPerson.Value.IsNullEmptyOrZero()). "errors.Add(Resx.GetString("Inv_msgPersonEmpty"))".
- "Net/Net.aspx.cs":661 · "ValidateInput" — if (!efSocket.Value.IsNullEmptyOrZero() && efEmployee.Value.IsNullEmptyOrZero() && efConnected.Value.IsNullEmptyOrZero()). "errors.Add(Resx.GetString("Inv_msgSocketOnlyWithEmployeeOrConnected"))".
- "Net/Net.aspx.cs":670 · "ValidateInput" — иначе для (!efSocket.Value.IsNullEmptyOrZero() && efEmployee.Value.IsNullEmptyOrZero() && efConnected.Value.IsNullEmptyOrZero()) → if (efSwitchTo.Value != "-1" && efExchangeWith.Value != "-1") → if (cbReturnDate.Checked) → if (efReturnDate.ValueDate < DateTime.Now.Date). "errors.Add(Resx.GetString("Inv_msgReturnPeriodExpired"))".

## Reports/Modifications

- "Reports/Modifications.aspx.cs". Найдены обработчики: FilterApply@102. Явного блокирующего правила по признакам выше не выделено.

## Telefon/BeelineParams

- "Telefon/BeelineParams.aspx.cs":238 · "BeforeSaveData" — if (!ValidateInput(out List<string> validList)). "return false;".
- "Telefon/BeelineParams.aspx.cs":249 · "ValidateInput" — if (string.IsNullOrEmpty(efTimeZone.Value)). "errors.Add("Необходимо указать Time Zone!")".
- "Telefon/BeelineParams.aspx.cs":252 · "ValidateInput" — if (string.IsNullOrEmpty(efEmailManager.Value)). "errors.Add("Необходимо указать Email менеджера!")".
- "Telefon/BeelineParams.aspx.cs":254 · "ValidateInput" — иначе для (string.IsNullOrEmpty(efEmailManager.Value)) → if (!Validation.IsEmail(efEmailManager.Value)). "errors.Add("Email менеджера указан некорректно!")".
- "Telefon/BeelineParams.aspx.cs":279 · "SaveData" — исключение (DetailedException e). "return;".

## Telefon/NumPool

- "Telefon/NumPool.aspx.cs":549 · "ValidateInput" — if (dbsNumberCapacity.ValueText.IsNullEmptyOrZero()). "errors.Add(Resx.GetString("msgNoDataField") + " «" + "Номерная ёмкость" + "»")".
- "Telefon/NumPool.aspx.cs":554 · "ValidateInput" — if (string.IsNullOrEmpty(inpCtrl.Value)). "errors.Add(Resx.GetString("msgNoDataField") + " «" + "Контроль" + "»")".
- "Telefon/NumPool.aspx.cs":558 · "ValidateInput" — if (numberTFOP.Value.IsNullEmptyOrZero()). "errors.Add(Resx.GetString("msgNoDataField") + " «" + "Номер ТфОП" + "»")".

## Telefon/Tel

Обязательность в разметке: "txtPhoneNumber" (Telefon/Tel.aspx:28), "dbsPhoneStation" (Telefon/Tel.aspx:34), "dbsPhoneType" (Telefon/Tel.aspx:43), "dbsCustomer" (Telefon/Tel.aspx:133), "rdbInsideHolding" (Telefon/Tel.aspx:232), "rdbLocalCity" (Telefon/Tel.aspx:233), "rdbInsideCountry" (Telefon/Tel.aspx:234), "rdbInternational" (Telefon/Tel.aspx:235), "rdbHotel" (Telefon/Tel.aspx:236), "rdbNo" (Telefon/Tel.aspx:246), "rdbYes" (Telefon/Tel.aspx:247), "rdbBold" (Telefon/Tel.aspx:248), "rdbBegin" (Telefon/Tel.aspx:249), "rbdBeginBold" (Telefon/Tel.aspx:250), "rdbAlways" (Telefon/Tel.aspx:251). Серверные проверки перечислены ниже при наличии.

- "Telefon/Tel.aspx.cs":2399 · "DeleteGroupPhone" — if (rowToDelete == null). "return;".
- "Telefon/Tel.aspx.cs":2430 · "DeleteEquipment" — if (rowToDelete == null). "return;".
- "Telefon/Tel.aspx.cs":2439 · "DeleteEquipment" — if (!Save(false, equipmentIds, DataSavingOptions.DisableEquipmentNtf, null, out needReloadEquipment)). "return;".
- "Telefon/Tel.aspx.cs":3607 · "Save" — if (Entity.IsModified && !ValidateBeforeSave(options)). "return false;".
- "Telefon/Tel.aspx.cs":3806 · "ValidateBeforeSave" — if (!V4Validation()). "return false;".
- "Telefon/Tel.aspx.cs":4085 · "Delete" — if (Phone.PhoneId > 0) → if (needSync && !syncEval). "return;".
- "Telefon/Tel.aspx.cs":4090 · "Delete" — if (Phone.PhoneId > 0) → if (syncEval). "return;".

## TerritorialEntity/PhoneCodeEntity_form

Обязательность в разметке: "dbsTerritory" (TerritorialEntity/PhoneCodeEntity_form.aspx:24), "efTelCode" (TerritorialEntity/PhoneCodeEntity_form.aspx:32), "efAreaCodeLength" (TerritorialEntity/PhoneCodeEntity_form.aspx:40), "ddlTelephoneType" (TerritorialEntity/PhoneCodeEntity_form.aspx:48). Серверные проверки перечислены ниже при наличии.

- "TerritorialEntity/PhoneCodeEntity_form.aspx.cs":242 · "DeleteData" — исключение (DetailedException e). "return;".
- "TerritorialEntity/PhoneCodeEntity_form.aspx.cs":272 · "SaveData" — if (!BeforeSaveData(needCloseForm)). "return;".
- "TerritorialEntity/PhoneCodeEntity_form.aspx.cs":281 · "SaveData" — исключение (DetailedException e). "return;".
- "TerritorialEntity/PhoneCodeEntity_form.aspx.cs":311 · "BeforeSaveData" — if (!ValidateInput(out validList)). "return false;".
- "TerritorialEntity/PhoneCodeEntity_form.aspx.cs":317 · "BeforeSaveData" — if (!TelefonCode.IsModified && needCloseForm). "return false;".
- "TerritorialEntity/PhoneCodeEntity_form.aspx.cs":332 · "ValidateInput" — if (dbsTerritory.Value.IsNullEmptyOrZero()). "errors.Add(Resx.GetString("msgNoDataField") + " «" + "Территория" + "»")".
- "TerritorialEntity/PhoneCodeEntity_form.aspx.cs":337 · "ValidateInput" — if (efTelCode.Value.IsNullEmptyOrZero()). "errors.Add(Resx.GetString("msgNoDataField") + " «" + Resx.GetString("Inv_lblTelephoneCode") + "»")".
- "TerritorialEntity/PhoneCodeEntity_form.aspx.cs":341 · "ValidateInput" — if (efAreaCodeLength.Value.IsNullEmptyOrZero()). "errors.Add(Resx.GetString("msgNoDataField") + " «" + Resx.GetString("Inv_lblAreaCodeLength") + "»")".
- "TerritorialEntity/PhoneCodeEntity_form.aspx.cs":345 · "ValidateInput" — if (string.IsNullOrEmpty(ddlTelephoneType.Value)). "errors.Add(Resx.GetString("msgNoDataField") + " «" + Resx.GetString("Inv_lblTelephoneType") + "»")".

## TerritorialEntity/TerritorialEntity_form

Обязательность в разметке: "ddlTerritoryType" (TerritorialEntity/TerritorialEntity_form.aspx:25), "efNameRus" (TerritorialEntity/TerritorialEntity_form.aspx:47), "efTelCode" (TerritorialEntity/TerritorialEntity_form.aspx:87), "efDirection" (TerritorialEntity/TerritorialEntity_form.aspx:95). Серверные проверки перечислены ниже при наличии.

- "TerritorialEntity/TerritorialEntity_form.aspx.cs":296 · "DeleteData" — исключение (DetailedException e). "return;".
- "TerritorialEntity/TerritorialEntity_form.aspx.cs":326 · "SaveData" — if (!BeforeSaveData(needCloseForm)). "return;".
- "TerritorialEntity/TerritorialEntity_form.aspx.cs":335 · "SaveData" — исключение (DetailedException e). "return;".
- "TerritorialEntity/TerritorialEntity_form.aspx.cs":363 · "BeforeSaveData" — if (!ValidateInput(out validList)). "return false;".
- "TerritorialEntity/TerritorialEntity_form.aspx.cs":369 · "BeforeSaveData" — if (!Terr.IsModified && needCloseForm). "return false;".
- "TerritorialEntity/TerritorialEntity_form.aspx.cs":384 · "ValidateInput" — if (efNameRus.Value.IsNullEmptyOrZero()). "errors.Add(Resx.GetString("msgNoDataField") + " «" + Resx.GetString("Inv_lblTerrNameRus") + "»")".
- "TerritorialEntity/TerritorialEntity_form.aspx.cs":388 · "ValidateInput" — if (efTelCode.Value.IsNullEmptyOrZero()). "errors.Add(Resx.GetString("msgNoDataField") + " «" + Resx.GetString("Inv_lblCountryPhoneCode") + "»")".
- "TerritorialEntity/TerritorialEntity_form.aspx.cs":393 · "ValidateInput" — if (efDirection.Value.IsNullEmptyOrZero()). "errors.Add(Resx.GetString("msgNoDataField") + " «" + Resx.GetString("TMD_TblColumn4") + "»")".

## TerritorialEntity/TerritorialEntity_search

- TerritorialEntity_search.aspx.cs:83–100, 134–135. Непосредственные добавление, переименование и удаление узлов отключены. Команды добавления дочерней и редактирования открывают карточку. Проверки записи см. в разделе TerritorialEntity/TerritorialEntity_form.

## TypeEquipment/TypeEquipmentMenu

Отдельная предзаписная проверка в файле формы не найдена.
