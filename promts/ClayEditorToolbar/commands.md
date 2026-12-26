# Исходные команды до миграции

Снимок содержимого ClayToolbar на 7fd0a480e9e0. Проверять также определения Options, обработчики, вложенные компоненты и условия снаружи панели. Это контрольная копия, код не вставлять в новый компонент целиком.

### ET-01 · [ModelEquipmentForm](../../src/Kesco.App.Web.Inventory/Components/Pages/Equipment/ModelEquipmentForm.razor#L28)

/Equipment/ModelEquipmentForm



```razor
<ClayToolbarButton Options="_okOptions" Disabled="@(_loading || _saving || !_loaded || !_canEdit || InputBlocked)" OnClick="@(() => SaveAsync(true))" />
            <ClayToolbarButton Options="_applyOptions" Disabled="@(!CanSave)" OnClick="@(() => SaveAsync(false))" />
            <ClayToolbarButton Options="_refreshOptions" Disabled="@(_loading || _saving)" OnClick="RefreshAsync" />
            <ClayToolbarButton Options="_cancelOptions" Disabled="@(_saving || _loading || _journalBusy)" OnClick="CancelAsync" />
```

### ET-02 · [PhoneTemplateForm](../../src/Kesco.App.Web.Inventory/Components/Pages/Equipment/PhoneTemplateForm.razor#L20)

/Equipment/PhoneTemplateForm



```razor
<ClayToolbarButton Options="_okOptions" Disabled="@(_loading || _saving || !_loaded || !_canEdit || TemplateWriteBlocked)" OnClick="@(() => SaveAsync(true))" />
            <ClayToolbarButton Options="_applyOptions" Disabled="@(!CanSave)" OnClick="@(() => SaveAsync(false))" />
            <ClayToolbarButton Options="_loadOptions" Disabled="@(_loading || _saving || !_canEdit || TemplateWriteBlocked)" OnClick="BrowseFileAsync" />
            <ClayToolbarButton Options="_refreshOptions" Disabled="@(_loading || _saving || _journalBusy || _model is null)" OnClick="RefreshAsync" />
            <ClayToolbarButton Options="_cancelOptions" Disabled="@(_saving || _journalBusy)" OnClick="CancelAsync" />
```

### ET-03 · [SocketForm](../../src/Kesco.App.Web.Locations/Components/Pages/Locations/SocketForm.razor#L15)

/SocketForm, /SocketForm.aspx, /Locations/SocketForm, /Locations/SocketForm.aspx



```razor
<ClayToolbarButton Options="_okOptions" Disabled="@(_loading || _saving || !_loaded)" OnClick="SaveAsync" />
            <ClayToolbarButton Options="_applyOptions" Disabled="@(!CanSave)" OnClick="ApplyAsync" />
            <ClayToolbarButton Options="_refreshOptions" Disabled="@(_loading || _saving)" OnClick="LoadAsync" />
            <ClayToolbarButton Options="_cancelOptions" Disabled="@(_loading || _saving)" OnClick="CancelAsync" />
```

### ET-04 · [EmployeeFieldsEditor](../../src/Kesco.App.Web.Users/Components/Pages/EmployeeFieldsEditor.razor#L13)

/userExtFields.aspx, /userExtFields

[UserExtFields](../../src/Kesco.App.Web.Users/Components/Pages/UserExtFields.razor#L1)

```razor
<ClayToolbarButton Options="_ok" Disabled="@(!CanCommit)" OnClick="@(() => SaveAsync(true))" />
                <ClayToolbarButton Options="_apply" Disabled="@(!CanCommit || !Dirty)" OnClick="@(() => SaveAsync(false))" />
                @if (string.IsNullOrEmpty(ReturnId) || ReturnId == "0")
                {
                    <ClayToolbarButton Options="_receipt" Disabled="@(_busy || _edit == null || Report == null)" OnClick="OpenReportAsync" />
                    <ClayToolbarButton Options="_photos" Disabled="@(_busy || _edit == null)" OnClick="OpenPhotosAsync" />
                }
                <ClayToolbarButton Options="_refresh" Disabled="@_busy" OnClick="ResetAsync" />
                <ClayToolbarButton Options="_cancel" Disabled="@_busy" OnClick="CancelAsync" />
```

### ET-05 · [PhonePoolAttributeForm](../../src/Kesco.App.Web.Inventory/Components/Pages/Equipment/PhonePoolAttribute/PhonePoolAttributeForm.razor#L16)

/Equipment/PhonePoolAtribute_form, /Equipment/PhonePoolAtribute_form.aspx



```razor
<ClayToolbarButton Options="Ok" Disabled="@(!CanCloseOrSave)" OnClick="@(() => SaveAsync(true))" />
            <ClayToolbarButton Options="ApplyButton" Disabled="@(!CanApply)" OnClick="@(() => SaveAsync(false))" />
            <ClayToolbarButton Options="ReloadButton" Disabled="@(!(CanRefresh || _writePending) || Loading || Busy || _confirmingDelete || _retryingRecovery)" OnClick="RefreshAttributeAsync" />
            @if (_card?.Attribute is not null && !_deleted)
            {
                <ClayToolbarButton Options="Delete" Disabled="@(!CanCommit || !CanDeleteAttribute || _confirmingDelete || _retryingRecovery)" OnClick="DeleteAsync" />
            }
            <ClayToolbarButton Options="CancelButton" Disabled="@(Loading || Busy || _confirmingDelete || _retryingRecovery)" OnClick="CancelAttributeAsync" />
```

### ET-06 · [NumPool](../../src/Kesco.App.Web.Inventory/Components/Pages/Telefon/NumPool.razor#L17)

/Telefon/NumPool, /Telefon/NumPool.aspx



```razor
<ClayToolbarButton Options="OkButton" Disabled="@(!CanSave)" OnClick="@(() => SaveAsync(true))" />
            <ClayToolbarButton Options="SaveButton" Disabled="@(!CanSave)" OnClick="@(() => SaveAsync(false))" />
            <ClayToolbarButton Options="ReloadButton" Disabled="@(!CanRefresh)" OnClick="RefreshNumPoolAsync" />
            <ClayToolbarButton Options="CancelButton" Disabled="@Busy" OnClick="CancelAsync" />
            @if (CanDelete)
            {
                <ClayToolbarButton Options="DeleteButton" Disabled="@(!CanCommit)" OnClick="DeleteAsync" />
            }
```

### ET-07 · [BeelineParamsForm](../../src/Kesco.App.Web.Inventory/Components/Pages/Telefon/Beeline/BeelineParamsForm.razor#L17)

/Telefon/BeelineParams, /Telefon/BeelineParams.aspx



```razor
<ClayToolbarButton Options="Ok" Disabled="@(Busy || Loading || _openingSim || ConfirmedCleanupPending || _contract is null || Draft is null || Dirty && !CanSave)"
                               OnClick="@(() => SaveAsync(true))" />
            <ClayToolbarButton Options="SaveButton" Disabled="@(!CanSave)" OnClick="@(() => SaveAsync(false))" />
            <ClayToolbarButton Options="ReloadButton" Disabled="@(!(CanRefresh || CanRetryRecovery) || _openingSim || _retryingRecovery)" OnClick="RefreshBeelineAsync" />
            <ClayToolbarButton Options="CancelButton" Disabled="@(Busy || Loading || _openingSim || _retryingRecovery)" OnClick="CancelBeelineAsync" />
```

### ET-08 · [PhoneCodeEntityForm](../../src/Kesco.App.Web.Inventory/Components/Pages/TerritorialEntity/PhoneCodeEntityForm.razor#L16)

/TerritorialEntity/PhoneCodeEntity_form, /TerritorialEntity/PhoneCodeEntity_form.aspx



```razor
<ClayToolbarButton Options="OkButton" Disabled="@(Busy || Loading || Draft is null || (Dirty && !CanCommitPhone))" OnClick="@(() => SaveAsync(true))" />
            <ClayToolbarButton Options="ApplyButton" Disabled="@(!Editable || !CanCommitPhone || !Dirty)" OnClick="@(() => SaveAsync(false))" />
            <ClayToolbarButton Options="ReloadButton" Disabled="@(!CanRefresh)" OnClick="RefreshPhoneAsync" />
            <ClayToolbarButton Options="CancelButton" Disabled="@Busy" OnClick="CancelAsync" />
            @if (CanDelete)
            {
                <ClayToolbarButton Options="DeleteButton" Disabled="@(!CanCommitPhone)" OnClick="DeleteAsync" />
            }
```

### ET-09 · [TerritorialEntityForm](../../src/Kesco.App.Web.Inventory/Components/Pages/TerritorialEntity/TerritorialEntityForm.razor#L16)

/TerritorialEntity/TerritorialEntity_form, /TerritorialEntity/TerritorialEntity_form.aspx



```razor
<ClayToolbarButton Options="OkButton" Disabled="@(Busy || Loading || Draft is null || Dirty && !CanCommit)" OnClick="@(() => SaveAsync(true))" />
            <ClayToolbarButton Options="ApplyButton" Disabled="@(!Editable || !CanCommit || !Dirty)" OnClick="@(() => SaveAsync(false))" />
            <ClayToolbarButton Options="_exportButton" Disabled="@(_exportDialogOpen || Busy || Loading || Clean?.Record.Id is not int exportId || exportId <= 0 || ExportUrl(exportId) is null)" OnClick="OpenExportAsync" />
            @if (CanDeleteTerritory)
            {
                <ClayToolbarButton Options="DeleteButton" Disabled="@(Dirty || !CanCommit)" OnClick="DeleteTerritoryAsync" />
            }
            <ClayToolbarButton Options="ReloadButton" Disabled="@(!CanRefresh)" OnClick="RefreshAsync" />
            <ClayToolbarButton Options="CancelButton" Disabled="@Busy" OnClick="CancelAsync" />
```

### ET-10 · [Tel](../../src/Kesco.App.Web.Inventory/Components/Pages/Telefon/Tel.razor#L37)

/Telefon/Tel, /Telefon/Tel.aspx



```razor
<ClayToolbarButton Options="_okOptions" Disabled="@(_loading || _saving || !_loaded || !_canEdit || _versionConflict || TelWriteBlocked || HasPendingSync || _deleted && _pendingOperations.Count == 0)" OnClick="@(() => SaveAsync(true))" />
            <ClayToolbarButton Options="_applyOptions" Disabled="@(!CanSave || HasPendingSync)" OnClick="@(() => SaveAsync(false))" />
            @if (_model?.Id > 0 && !_deleted)
            {
                <ClayToolbarButton Options="_copyOptions" Disabled="@(_loading || _saving)" OnClick="CopyAsync" />
                <ClayToolbarButton Options="_deleteOptions" Disabled="@(_loading || _saving || !_canEdit || _versionConflict || TelWriteBlocked || HasPendingSync)" OnClick="DeleteAsync" />
            }
            <ClayToolbarButton Options="_refreshOptions" Disabled="@(_loading || _saving || _deleted || _telEditorTransition || _telCloseRevision is not null)" OnClick="RefreshTelAsync" />
            <ClayToolbarButton Options="_cancelOptions" Disabled="@(_saving || _telEditorTransition)" OnClick="CancelAsync" />
```

### ET-11 · [Net](../../src/Kesco.App.Web.Inventory/Components/Pages/Net/Net.razor#L18)

/Net/Net



```razor
<ClayToolbarButton Options="_okOptions" Disabled="@(_loading || _saving || _poeRunning || !_loaded || CurrentUser is null || RequiresReconciliation || OperationBlocked || InputBlocked)" OnClick="@(() => SaveAsync(true))" />
            <ClayToolbarButton Options="_applyOptions" Disabled="@(!CanSave)" OnClick="@(() => SaveAsync(false))" />
            <ClayToolbarButton Options="_refreshOptions" Disabled="@(_loading || _saving || _poeRunning || !_loaded || CurrentUser is null || _inspectingOperation)" OnClick="RefreshAsync" />
            @if (_model?.Poe == 1)
            {
                <ClayToolbarButton Options="_poeOptions" Disabled="@(_loading || _saving || _poeRunning || CurrentUser is null || OperationBlocked || RawInputBlocked)" OnClick="RestartPoeAsync" />
            }
            <ClayToolbarButton Options="_cancelOptions" Disabled="@(_loading || _saving || _poeRunning || _inspectingOperation)" OnClick="CancelAsync" />
```

### ET-12 · [UserFilling](../../src/Kesco.App.Web.Users/Components/Pages/UserFilling.razor#L29)

/userFilling.aspx, /userFilling



```razor
<ClayToolbarButton Options="_ok" Disabled="@(!CanWrite)" OnClick="@(() => SaveAsync(true))" />
            <ClayToolbarButton Options="_apply" Disabled="@(!CanWrite || !Dirty)" OnClick="@(() => SaveAsync(false))" />
            <ClayToolbarButton Options="_refresh" Disabled="@(_busy || _completed)" OnClick="RefreshAsync" />
            <ClayToolbarButton Options="_cancel" Disabled="@_busy" OnClick="CancelAsync" />
```

### ET-13 · [PhotoUploadForm](../../src/Kesco.App.Web.Users/Components/Pages/PhotoUploadForm.razor#L13)

/addPhoto.aspx + AddPhotoDialog

[AddPhoto](../../src/Kesco.App.Web.Users/Components/Pages/AddPhoto.razor#L1) · [AddPhotoDialog](../../src/Kesco.App.Web.Users/Components/Pages/AddPhotoDialog.razor#L1)

```razor
<ClayToolbarButton Options="_ok" Disabled="@(!CanSave)" OnClick="@(() => SaveAsync(true))" />
            <ClayToolbarButton Options="_apply" Disabled="@(!CanSave)" OnClick="@(() => SaveAsync(false))" />
            <ClayToolbarButton Options="_refresh" Disabled="@(_saving || _reading)" OnClick="Reset" />
            <ClayToolbarButton Options="_cancel" Disabled="_saving" OnClick="Cancelled" />
```

### ET-14 · [ResourceLists](../../src/Kesco.App.Web.Resources/Components/Pages/ResourceLists.razor#L19)

/ResOrgList.aspx, /ResOrgList, /ResUserList.aspx, /ResUserList



```razor
<ClayToolbarButton Options="_ok" Disabled="@(_busy || _people?.Busy == true || _row == null)" OnClick="@(() => SaveAsync(true))" />
            <ClayToolbarButton Options="_apply" Disabled="@(!Modified || _busy || _people?.Busy == true)" OnClick="@(() => SaveAsync(false))" />
            <ClayToolbarButton Options="_cancel" Disabled="@(_busy || _people?.Busy == true)" OnClick="CancelAsync" />
```

### ET-15 · [ResourceCard](../../src/Kesco.App.Web.Resources/Components/Pages/ResourceCard.razor#L20)

/Resource.aspx, /Resource + /, /Search, /Search.aspx

[ResourceForm](../../src/Kesco.App.Web.Resources/Components/Pages/ResourceForm.razor#L1) · [Home](../../src/Kesco.App.Web.Resources/Components/Pages/Home.razor#L1)

```razor
@if (!Embedded)
            {
                @if (!Creating && Locate.HasDelegate)
                {
                    <ClayButton Icon="@Icons.Material.Filled.ArrowBack" Text="Показать в справочнике ресурсов"
                                Disabled="@(_saving || Modified)" OnClick="Locate" />
                }
                <ClayToolbarButton Options="_ok" Disabled="@(_saving || (Creating && !Writable))" OnClick="@(() => SaveAsync(true))" />
            }
            <ClayToolbarButton Options="_apply" Disabled="@(!Writable || !Modified || _saving)" OnClick="@(() => SaveAsync(false))" />
            @if (!Embedded && !Creating && Row.Editable)
            {
                <ClayToolbarButton Options="_child" Disabled="@(_saving || Modified)" OnClick="@(() => Command.InvokeAsync(ResourceAction.Child))" />
                @if (Row.Parent is > 0)
                {
                    <ClayToolbarButton Options="_delete" Disabled="@(_saving || Modified)" OnClick="@(() => Command.InvokeAsync(ResourceAction.Delete))" />
                    <ClayToolbarButton Options="_copy" Disabled="@(_saving || Modified)" OnClick="@(() => Command.InvokeAsync(ResourceAction.Copy))" />
                }
            }
            @if (!Creating && ResourceAccess.HasAccountingRole(Employee))
            {
                <ClayToolbarButton Options="_export" Disabled="@(_saving || Modified)" OnClick="ExportAsync" />
            }
            <ClayToolbarButton Options="_reset" Disabled="@(_saving || (Embedded && !Modified))" OnClick="CancelAsync" />
```

### ET-16 · [DutyEditor](../../src/Kesco.App.Web.Inventory/Components/Pages/Duty/DutyEditor.razor#L10)

/Duty/duty_form, /Duty/duty_form.aspx

[DutyPage](../../src/Kesco.App.Web.Inventory/Components/Pages/Duty/DutyPage.razor#L1)

```razor
@if (_draft is not null && _original?.Closed != 1)
            {
                <div @ref="_saveControl">
                    <ClayToolbarButton Options="SaveButton" Disabled="@(!CanSave)" OnClick="SaveAsync" />
                </div>
            }
            <ClayToolbarButton Options="CancelButton" Disabled="@(_loading || _busy || _applyingRaw)" OnClick="CancelAsync" />
```

### ET-17 · [SlBlForm](../../src/Kesco.App.Web.Inventory/Components/Pages/Equipment/SlBlForm.razor#L12)

/Equipment/SlBl_form, /Equipment/SlBl_form.aspx

[SlBlRoute](../../src/Kesco.App.Web.Inventory/Components/Pages/Equipment/SlBlRoute.razor#L1)

```razor
<ClayToolbarButton Options="SaveButton" Disabled="@(!CanSave)" OnClick="SaveAsync" />
            <ClayToolbarButton Options="RefreshButton" OnClick="RefreshAsync" Disabled="@(_busy || _applyingRaw || _editorClosed)" />
            <ClayToolbarButton Options="CloseButton" OnClick="CloseAsync" Disabled="@(_busy || _applyingRaw || _pendingDraftClose is not null)" />
```

### ET-18 · [SimFmtnForm](../../src/Kesco.App.Web.Inventory/Components/Pages/Equipment/SimFmtnForm.razor#L17)

/Equipment/SIM_FMTN, /Equipment/SIM_FMTN.aspx



```razor
<ClayToolbarButton Options="OkButton" Disabled="@(_confirmingDelete || ChangingIdentity || StorageBlocked || Busy || Loading || Draft is null || (Dirty && !CanCommit))" OnClick="SaveAsync" />
            <ClayToolbarButton Options="ReloadButton" Disabled="@(_confirmingDelete || !CanRefresh)" OnClick="RefreshAsync" />
            <ClayToolbarButton Options="CancelButton" Disabled="@(Busy || _confirmingDelete)" OnClick="CancelAsync" />
            @if (CanDelete)
            {
                <ClayToolbarButton Options="DeleteButton" Disabled="@(_confirmingDelete || ChangingIdentity || !CanCommit)" OnClick="DeleteAsync" />
            }
```

### ET-19 · [LocationForm](../../src/Kesco.App.Web.Locations/Components/Pages/Locations/LocationForm.razor#L15)

/LocationForm, /LocationForm.aspx, /Locations/LocationForm, /Locations/LocationForm.aspx



```razor
<ClayToolbarButton Options="_okOptions" Disabled="@(_loading || _saving || !_loaded)" OnClick="SaveAsync" />
            <ClayToolbarButton Options="_refreshOptions" Disabled="@(_loading || _saving)" OnClick="LoadAsync" />
            <ClayToolbarButton Options="_cancelOptions" Disabled="@(_loading || _saving)" OnClick="CancelAsync" />
```

### ET-20 · [Workplace](../../src/Kesco.App.Web.Users/Components/Pages/Workplace.razor#L24)

/Location.aspx, /Location



```razor
<ClayToolbarButton Options="_ok" Disabled="@(!Ready)" OnClick="@(() => SubmitAsync(false))" />
            <ClayToolbarButton Options="_apply" Disabled="@(!Ready || !Dirty)" OnClick="@(() => SubmitAsync(false))" />
            @if (_source.HasValue)
            {
                <ClayToolbarButton Options="_delete" Disabled="@(!Ready || _row!.Protected)" OnClick="@(() => SubmitAsync(true))" />
            }
            <ClayToolbarButton Options="_refresh" Disabled="@(_busy || _completed)" OnClick="RefreshAsync" />
            <ClayToolbarButton Options="_cancel" Disabled="@_busy" OnClick="CancelAsync" />
```

### ET-21 · [StoreOrder](../../src/Kesco.App.Web.Stores/Components/Pages/StoreOrder.razor#L20)

/StoreOrder, /StoreOrder.aspx



```razor
<MudButton StartIcon="@Icons.Material.Filled.Check" Disabled="@(!CanSave)" OnClick="@(()=>Save(true))">ОК</MudButton>
            <MudButton StartIcon="@Icons.Material.Filled.Save" Disabled="@(!CanSave)" OnClick="@(()=>Save(false))">Сохранить</MudButton>
            @if(_plan is {} opened)
            {
                <MudButton StartIcon="@Icons.Material.Filled.Close" Disabled="Locked" OnClick="@(()=>Load(opened.Report,[]))">Отмена</MudButton>
            }
            <MudButton StartIcon="@Icons.Material.Filled.ExitToApp" Disabled="Locked" OnClick="@(()=>Request(0))">Закрыть</MudButton>
```

### ET-22 · [EquipmentIns](../../src/Kesco.App.Web.Inventory/Components/Pages/Equipment/EquipmentIns.razor#L34)

/Equipment/EquipmentIns



```razor
<ClayToolbarButton Options="_okOptions" Disabled="@(_loading || _saving || !_loaded || !_canEdit || CreationBlocked)" OnClick="@(() => SaveAsync(true))" />
            <ClayToolbarButton Options="_applyOptions" Disabled="@(!CanSave)" OnClick="@(() => SaveAsync(false))" />
            <ClayToolbarButton Options="_refreshOptions" Disabled="@(_loading || _saving || _applyingCreationRaw)" OnClick="RefreshAsync" />
            @if (_createdEquipmentId is not null && !CreationBlocked)
            {
                <ClayToolbarButton Options="_openCreatedOptions" Disabled="@_saving" OnClick="OpenCreatedEquipment" />
                <ClayToolbarButton Options="_newCreationOptions" Disabled="@_saving" OnClick="BeginAnotherCreationAsync" />
            }
            @if (_draftNeedsReview && !_sourceUnavailable)
            {
                <ClayToolbarButton Options="_reviewCreationOptions" Disabled="@(_saving || _creationRawPending)" OnClick="AcceptCreationBaselineAsync" />
            }
            <ClayToolbarButton Options="_cancelOptions" Disabled="@(_saving || _loading || _applyingCreationRaw || _pendingCreationClose is not null)" OnClick="CancelAsync" />
```

### ET-23 · [EquipmentForm](../../src/Kesco.App.Web.Inventory/Components/Pages/Equipment/EquipmentForm.razor#L34)

/Equipment/EquipmentForm



```razor
@if (ShowOperations)
            {
                <ClayMenu Icon="@Icons.Material.Filled.ArrowDropDown" ButtonOptions="_operationsOptions"
                          AnchorOrigin="Origin.BottomLeft" TransformOrigin="Origin.TopLeft"
                          Disabled="@(_loading || _saving || !_loaded || MainCloseInProgress || _mainDraftCancelled)">
                    @if (CanConfigurePhone)
                    {
                        <MudMenuItem Icon="@Icons.Material.Filled.SettingsPhone" OnClick="ConfigurePhoneEquipmentAsync">
                            Настроить оборудование
                        </MudMenuItem>
                    }
                    @if (_canManageUps)
                    {
                        <MudMenuItem Icon="@Icons.Material.Filled.Power" OnClick="OpenUpsLinkDialogAsync">
                            Подключить к UPS
                        </MudMenuItem>
                    }
                    @if (_canChangeNetwork)
                    {
                        <MudMenuItem Icon="@(_networkAttachmentCount == 0 ? Icons.Material.Filled.Link : Icons.Material.Filled.LinkOff)"
                                     OnClick="@(() => SetNetworkAttachmentAsync(_networkAttachmentCount == 0))">
                            @(_networkAttachmentCount == 0 ? "Подключить к локальной сети" : "Отключить от локальной сети")
                        </MudMenuItem>
                    }
                </ClayMenu>
            }
            <ClayToolbarButton Options="_okOptions" Disabled="@(_loading || _saving || !MainCloseInProgress && !_mainDraftCancelled &&
                (!_loaded || !_canEdit || !MainRawReady || EquipmentRecoveryWriteBlocked))" OnClick="@(() => SaveAsync(true))" />
            <ClayToolbarButton Options="_applyOptions" Disabled="@(!CanSave)" OnClick="@(() => SaveAsync(false))" />
            @if (ShowSimDetail)
            {
                <ClayToolbarButton Options="_simDetailOptions" Disabled="@(_loading || _saving || !_loaded)" OnClick="OpenSimDetailAsync" />
            }
            <ClayToolbarButton Options="_copyOptions" Disabled="@(_loading || _saving || !_loaded)" OnClick="CopyAsync" />
            <ClayToolbarButton Options="_refreshOptions" Disabled="@(_loading || _saving || !_loaded)" OnClick="RefreshAsync" />
            <ClayToolbarButton Options="_cancelOptions" Disabled="@_saving" OnClick="CancelAsync" />
            @if (ShowPhoneConfig)
            {
                <ClayToolbarButton Options="_phoneConfigOptions" Disabled="@(_loading || _saving || !_loaded || !_canViewPhoneConfig)" OnClick="OpenPhoneConfigAsync" />
            }
            @if (ShowNetworkName)
            {
                <ClayToolbarButton Options="_networkHistoryOptions" Disabled="@(_loading || _saving || !_loaded)" OnClick="OpenNetworkNameHistoryAsync" />
            }
```
