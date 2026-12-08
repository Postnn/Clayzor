# 45 из 45 (D10) — встроенные редакторы, переходы и меню

| Путь legacy | Условие, текст и эффект | Clayzor |
|---|---|---|
| `TerritorialEntity_form.aspx:101–105`, `TerritorialEntity_form.aspx.cs:243–258,415+`, `Kesco.TerritoriesForm.js:10–12,35–90` | Для доступной территории экспорт открывался во встроенном iframe с заголовком «Выполнить экспорт в 1С» и кнопкой «Закрыть». Закрытие не подтверждает экспорт. | `TerritorialEntityForm.OpenExportAsync` и `TerritoryExportDialog` восстанавливают тот же режим. До открытия подтверждаются сотрудник, доступность и ID. Отсутствующий адрес оставляет кнопку недоступной, двойное открытие исключено. `DirOU=15` и ID сохраняются. Закрытие снимает диалог без дополнительной команды. Проверено на подставном адресе, реальный экспорт не выполнялся. |
| `Net.aspx.cs`, `PhoneCodeEntity_form.aspx.cs` и F24/F26 | Связанные карточки открываются независимо, без записи в исходную форму. | У `Net.OpenEquipmentAsync` и `PhoneCodeEntityForm.OpenTerritoryAsync` отказ окна теперь виден в исходной карточке. Поздний ответ не обновляет сменившийся контекст. Стабильные ключи окон и прямой переход сохранены. |
| `TerritorialEntity_search.aspx(.cs)` и F25–F27 | Окно поиска возвращает выбранное значение по заявке. Новая карточка телефонного кода открывается только с допустимым контекстом территории. | `TerritorialEntitySearch` и `PhoneCodeEntityForm` используют `WindowService` и защищённый возврат из D05. Закрытие без выбора не принимает пустую запись. Ввод родительской формы не записывается ссылкой. |
| `Equipment_form.aspx(.cs)`, `EquipmentIns.aspx`, `ModelEquipmentForm.aspx`, F04–F15 | Карточки/просмотры открываются отдельно. Дочерние редакторы редактируют свой снимок. Согласие и отказ не равны открытию. | `EquipmentForm.OpenWindowAsync` передаёт оконные ключи, `ShowDialogAsync<T>` открывает встроенные редакторы и проверяет контекст при возврате. Отмена готового редактора относится к D04, история к D02. `EquipmentIns` и редактор модели сохраняют прежние совместимые ссылки просмотра и протоколы выбора. |
| `Tel.aspx(.cs)`, `FinderTel.aspx(.cs)`, `Finder.aspx(.cs)`, F21/F31/F32 | Выбор номера или оборудования отдаётся вызывающему окну. Просмотр не выбирает строку, отмена не пишет. | `EquipmentForm.FinderTel` и `Tel.Finder` ждут подтверждённого возврата. `Finder` использует отдельный маршрут просмотра. Редакторы `Tel` встроены и меняют только родительский ввод до Save (D01/D07). |
| `default.aspx`, `MainMenu.cs`, F33/F34/D03 | Разделы строятся по текущему контексту и правам. Недоступный отчёт показывает причину. Печать, удаление и очистка параметров имеют самостоятельные исходы. | `InventoryMainMenu` не превращает действие меню в SQL-команду; отказ адреса отчёта предупреждает на месте. `ClayGrid` отвечает только за свои команды и текущий запрос, включая отмену диалогов колонок (D09). |
| `LocationFact.aspx`, `duty_form.aspx`, `Maintenance.aspx`, `Modifications.aspx`, `NumPool.aspx`, F01/F02/F20/F22/F30 | Карточки и инструкции — переходы, а не действия подтверждения. | Windows-обёртки возвращают пользователю предупреждение при заблокированном окне. Подтверждение факта или выполнения остаётся самостоятельным действием формы, без побочной записи из ссылки. |

## Прямые точки вызова в Inventory

Перечислены помощники окна, диалоги и JS-переходы, включая демонстрационный `SelectTest`. Для встроенных generic-редакторов последствия определяются вызывающими страницами, проверенными в F04–F12 и D01–D09.

```text
.\Pages\SelectTest.razor:148:        await AdvancedSearchService.OpenAcknowledgedAsync<Employee, int?>(url, context.ApplyAsync, _pageCts.Token);
.\Pages\SelectTest.razor:157:        await JS.InvokeVoidAsync("clayOpen", $"{formUrl}{separator}id={employee.Id}", "_blank");
.\Pages\Maintenance\MaintenancePage.Cancel.cs:81:            var dialog = await Dialogs.ShowExAsync<ClayEditorCancelDialog>("Отмена вопроса", parameters,
.\Pages\Inv\LocationFact.razor.cs:680:            var dialog = await Dialogs.ShowExAsync<ClayEditorCancelDialog>("Отмена изменений",
.\Pages\Inv\LocationFact.razor.cs:802:        if (!await Windows.OpenAsync(url, "location-fact:" + url, Token)) PageMessage = "Браузер заблокировал открытие карточки.";
.\Pages\Inv\LocationFact.razor.cs:873:        var dialog = await Dialogs.ShowExAsync<ConfirmDialog>("Закрытие формы", parameters,
.\Pages\Reports\Modifications.razor.cs:255:            if (!await Windows.OpenAsync(url, "report:" + url, _lifetime.Token) && !_disposed)
.\Pages\Maintenance\MaintenancePage.razor.cs:299:            var dialog = await Dialogs.ShowExAsync<ConfirmDialog>(Question, parameters,
.\Pages\Maintenance\MaintenancePage.razor.cs:385:            if (!await Windows.OpenAsync(url, key, _lifetime.Token))
.\Pages\TerritorialEntity\TerritorialEntityCardBase.cs:397:            var dialog = await Dialogs.ShowExAsync<ClayEditorCancelDialog>("Отмена изменений",
.\Pages\TerritorialEntity\TerritorialEntityCardBase.cs:649:        var dialog = await Dialogs.ShowExAsync<ConfirmDialog>(title, parameters, new DialogOptionsEx { DragMode = MudDialogDragMode.Simple });
.\Pages\TerritorialEntity\TerritorialEntityCardBase.cs:754:                var dialog = await Dialogs.ShowExAsync<DraftConflictDialog>("Сверка карточки", parameters,
.\Pages\TerritorialEntity\PhoneCodeEntityForm.razor.cs:403:                ? await TerritorySearch.OpenRecoverableAsync(url, false, proof, Ready, SaveRequest, Apply, ct)
.\Pages\TerritorialEntity\PhoneCodeEntityForm.razor.cs:435:            if (!await WindowService.OpenAsync(Navigation.ToAbsoluteUri(TerritorialEntityRoutes.TerritoryEdit(item.Id)).AbsoluteUri,
.\Pages\TerritorialEntity\PhoneCodeEntityForm.razor.cs:554:        var dialog = await Dialogs.ShowExAsync<ConfirmDialog>(title, parameters,
.\Pages\TerritorialEntity\TerritorialEntityForm.razor.cs:278:        var dialog = await Dialogs.ShowExAsync<ConfirmDialog>(title, parameters,
.\Pages\TerritorialEntity\TerritorialEntityForm.razor.cs:369:            var dialog = await Dialogs.ShowExAsync<TerritoryExportDialog>("Выполнить экспорт в 1С", parameters,
.\Pages\TerritorialEntity\TerritorialEntityForm.razor.cs:394:            if (Current() && !await WindowService.OpenAsync(Navigation.ToAbsoluteUri(TerritorialEntityRoutes.PhoneCreate(id)).AbsoluteUri,
.\Pages\Telefon\TelRelationDraftSession.cs:166:                _cancelChoice = await _dialogs.ShowExAsync<ClayEditorCancelDialog>("Отмена изменений", parameters,
.\Pages\Net\Net.razor.cs:663:            if (!await WindowService.OpenAsync(target, "equipment-form", _pageCts.Token) && IsCurrent(version, portId))
.\Pages\Net\Net.razor.cs:688:        var dialog = await DialogService.ShowExAsync<ConfirmDialog>(title, parameters,
.\Pages\TerritorialEntity\TerritorialEntitySearch.razor.cs:367:            if (!await WindowService.OpenAsync(Navigation.ToAbsoluteUri(route).AbsoluteUri, window, _lifetime.Token) &&
.\Pages\Telefon\Tel.razor.cs:1362:        var dialog = await DialogService.ShowExAsync<T>(title, parameters,
.\Pages\Telefon\Tel.razor.cs:1377:        var dialog = await DialogService.ShowExAsync<ConfirmDialog>(title, parameters,
.\Pages\Telefon\Tel.razor.cs:1386:        if (!await Windows.OpenAsync(Navigation.ToAbsoluteUri(url).AbsoluteUri, formKey, _pageCts.Token) && !_disposed)
.\Pages\Net\Net.Cancel.cs:96:                var dialog = await DialogService.ShowExAsync<ClayEditorCancelDialog>("Отмена изменений",
.\Pages\Duty\DutyEditor.razor.cs:820:            if (!await Windows.OpenAsync(url, key, _lifetime.Token))
.\Pages\Telefon\PhoneParallelCallDialog.razor:111:            var confirmation = await Dialogs.ShowExAsync<ConfirmDialog>("Удаление номера", parameters,
.\Pages\Equipment\Details\EquipmentEditorDialogBase.cs:133:                var prompt = await CancellationDialogs.ShowExAsync<ClayEditorCancelDialog>("Отмена изменений", parameters,
.\Pages\Telefon\NumPool.razor.cs:276:        var dialog = await Dialogs.ShowExAsync<ConfirmDialog>(title, parameters,
.\Pages\Telefon\NumPool.razor.cs:336:        if (!await Windows.OpenAsync(url, "numpool-link:" + url, Lifetime)) Message = "Браузер заблокировал открытие карточки.";
.\Pages\Duty\DutyEditor.Cancel.cs:90:            var dialog = await Dialogs.ShowExAsync<ClayEditorCancelDialog>("Отмена изменений", parameters,
.\Pages\Default\Finder.razor.cs:54:            if (!await Windows.OpenAsync(EquipmentUrl(id), $"equipment-form:{id}", ct) && !ct.IsCancellationRequested && !CanRetry)
.\Pages\Telefon\Tel.Finder.cs:36:                .OpenAcknowledgedAsync<PhoneEquipmentLookup, PhoneEquipmentKey>(
.\Pages\Equipment\Details\EquipmentLocationDialog.razor:148:        await JS.InvokeVoidAsync("clayOpen", EquipmentIns.BuildEditUrl(Configuration["URI_user_form"]!, employee.Id), "_blank");
.\Pages\Telefon\Tel.EditorActions.cs:53:            var dialog = await DialogService.ShowExAsync<ClayEditorCancelDialog>("Отмена изменений",
.\Pages\Equipment\EquipmentIns.Cancel.cs:96:            var dialog = await DialogService.ShowExAsync<ClayEditorCancelDialog>("Отмена изменений", parameters,
.\Pages\Equipment\EquipmentForm.FinderTel.cs:37:            await window.OpenAcknowledgedAsync<PhoneNumberLookup, int?>(
.\Pages\Equipment\EquipmentForm.Cancel.cs:287:        var dialog = await DialogService.ShowExAsync<ClayEditorCancelDialog>("Отмена изменений", new DialogParameters(),
.\Pages\Equipment\Details\EquipmentResponsibleDialog.razor:226:        await JS.InvokeVoidAsync("clayOpen", EquipmentIns.BuildEditUrl(Configuration["URI_user_form"]!, employee.Id), "_blank");
.\Pages\Telefon\Beeline\BeelineParamsForm.razor.cs:438:            if (!await Windows.OpenAsync(Navigation.ToAbsoluteUri($"/Equipment/EquipmentForm?id={id}").AbsoluteUri,
.\Pages\Equipment\EquipmentForm.razor.cs:444:        if (!await Windows.OpenAsync(Navigation.ToAbsoluteUri(url).AbsoluteUri, formKey, _pageCts.Token) && !_disposed)
.\Pages\Equipment\EquipmentForm.razor.cs:2612:        await DialogService.ShowExAsync<EquipmentNetworkNameHistoryDialog>(
.\Pages\Equipment\EquipmentForm.razor.cs:4082:            var dialog = await DialogService.ShowExAsync<T>(title, parameters, options);
.\Pages\Equipment\EquipmentForm.razor.cs:4154:        var dialog = await DialogService.ShowExAsync<ConfirmDialog>(
.\Pages\Equipment\Details\EquipmentSoftwareDialog.razor:131:                var confirmation = await ConfirmationDialogs.ShowExAsync<ConfirmDialog>("Сообщение", parameters, new DialogOptionsEx { DragMode = MudDialogDragMode.Simple });
.\Pages\Equipment\Details\EquipmentUpsDialog.razor:283:            var confirmation = await DialogService.ShowExAsync<ConfirmDialog>("Удаление сервера", parameters, new DialogOptionsEx { DragMode = MudDialogDragMode.Simple });
.\Pages\Equipment\Details\EquipmentUpsDialog.razor:390:            var reference = await DialogService.ShowExAsync<EquipmentUpsTestDialog>("Тестирование UPS", parameters,
.\Pages\Equipment\EquipmentIns.LookupActions.cs:48:        await JS.InvokeVoidAsync("clayOpen", _pageCts.Token, url, "_blank");
.\Pages\Equipment\EquipmentIns.LookupActions.cs:88:                .OpenAcknowledgedAsync<TItem, int?>(url, async (result, token) =>
.\Pages\Equipment\ModelEquipmentForm.Cancel.cs:68:            var dialog = await DialogService.ShowExAsync<ClayEditorCancelDialog>("Отмена изменений", parameters,
.\Pages\Equipment\EquipmentIns.razor.cs:700:        await JS.InvokeVoidAsync("clayOpen", BuildEditUrl(Configuration["URI_user_form"]!, employee.Id), "_blank");
.\Pages\Equipment\EquipmentIns.razor.cs:761:        var dialog = await DialogService.ShowExAsync<ConfirmDialog>(
.\Pages\Equipment\PhoneTemplateForm.razor.cs:181:                var dialog = await DialogService.ShowExAsync<ConfirmDialog>("Сообщение",
.\Pages\Equipment\ModelEquipmentForm.razor.cs:611:        var dialog = await DialogService.ShowExAsync<ConfirmDialog>(title, parameters, new DialogOptionsEx { DragMode = MudDialogDragMode.Simple });
.\Pages\Equipment\ModelEquipmentForm.razor.cs:635:            var result = await AdvancedSearchService.OpenAsync<ResourceLookup, int?>(url, token);
.\Pages\Equipment\ModelEquipmentForm.razor.cs:657:        await JS.InvokeVoidAsync("clayOpen", AppendQuery(GetConfiguredUrl("URI_resource_form"), $"id={resource.Id}"), "_blank");
.\Pages\Equipment\ModelEquipmentForm.razor.cs:662:            await JS.InvokeVoidAsync("clayOpen", $"/Equipment/PhoneTemplateForm?id={_model.Id}", "_blank");
.\Pages\Equipment\Details\EquipmentUpsTestDialog.razor:233:                var question = await CancellationDialogs.ShowExAsync<ClayEditorCancelDialog>("Отмена изменений", parameters,
.\Pages\Equipment\Details\EquipmentUpsTestDialog.razor:385:                var warning = await CancellationDialogs.ShowExAsync<ConfirmDialog>("Предупреждение", parameters, new DialogOptionsEx { DragMode = MudDialogDragMode.Simple });
.\Pages\Equipment\PhoneTemplateForm.Cancellation.cs:176:        var dialog = await DialogService.ShowExAsync<ConfirmDialog>(title, new DialogParameters
.\Pages\Equipment\PhoneTemplateForm.Cancellation.cs:415:        var dialog = await DialogService.ShowExAsync<ClayEditorCancelDialog>("Отмена изменений", parameters,
.\Pages\Equipment\PhonePoolAttribute\PhonePoolAttributeForm.razor.cs:237:            var dialog = await Dialogs.ShowExAsync<ConfirmDialog>("Внимание!", parameters,
.\Pages\Equipment\SlBlForm.razor.cs:722:        var dialog = await Dialogs.ShowExAsync<ClayEditorCancelDialog>("Отмена изменений", new DialogParameters(),
.\Pages\Equipment\SlBlForm.razor.cs:798:        var dialog = await Dialogs.ShowExAsync<ConfirmDialog>(title, new DialogParameters<ConfirmDialog>
```

Тесты следовали за сверкой. Встроенный экспорт проверен на подставном адресе и без выполнения реальной команды. Проверка не утверждает, что сервер 1С разрешает iframe при реальных настройках заголовков. Браузер и живая БД не запускались.
