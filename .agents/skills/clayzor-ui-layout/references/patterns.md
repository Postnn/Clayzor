# Каталог фрагментов Clayzor

Пути приложений ниже даны от src/Kesco.App.Web.<приложение>/Components/Pages. При смене SHA сверь локальный файл с реестром аудита. Выбирай по роли экрана и владению состоянием. Даже удачный образец не подтверждает права, формат обмена или геометрию другой формы.

| Задача | Открыть | Что заимствовать | Не распространять |
|---|---|---|---|
| Общая строка над фильтрами и результатами | Persons/Home.razor 22–106, ../PersonSearchFilters.razor | Commands, одна рамка, общая строка, Tree для фильтров, Details для результатов | Коды флагов, ручной фокус, специальную ширину |
| Организации, поиск и корзина | Users/Search.razor 22–115 | Дерево слева, поле в Details, отдельный выбранный набор ниже результатов. Идентификаторы двух гридов различны | Исключения по сотрудникам, переопределения полей из app.css |
| Рабочее место с меню | Locations/Locations/Search.razor 10–291 | ClayInventoryMainMenu перед ClaySearchPage, HasMenu=true, дерево и разные правые таблицы | Размер дерева, состав меню и права Locations |
| Поиск с изменяемым режимом меню | Inventory/TerritorialEntity/TerritorialEntitySearch.razor 8–20, Inventory/Home.razor 4–21 | Меню и HasMenu зависят от одного условия. TitleChanged у динамического грида | QueryId, специфичные настройки оборудования |
| Длинный редактор | Inventory/Equipment/EquipmentForm.razor 60 и далее, Inventory/Telefon/Tel.razor | ClayEntityForm, Toolbar, присутствие, готовность, секции и изменённые поля, состояние сохранения | Разрешения, телефонию, порядок бизнес-команд другой сущности |
| Короткий редактор | Locations/Locations/SocketForm.razor 11–75 | Changed, кнопки принятия и применения, Ready, блокировка на сохранении | Не считать достаточной реализацией всех FORM |
| Вложенный редактор | Inventory/Equipment/Details/EquipmentLocationDialog.razor 1–91, EquipmentForm.razor.cs 4089–4121 | ClayEditorFocusScope, зависимое обязательное поле, диалог с перетаскиванием | Условие «На руках», реализацию бизнес-решения и тайминги |
| Справочник с карточкой | Resources/Home.razor 22–124 и ResourceCard.razor 54–165, 546–564 | Один редактор в контексте дерева, дочерние вкладки с ключами, возврат к актуальной области | Общий перенос CSS с subgrid требует проверки контейнера |
| Табличная часть | Resources/ResourceCard.razor 125–138, 291, 330, 465 | Items, OnAdd, RowActions, ShowAddButton зависит от права и единицы. Проверь запрет действия у потребителя | Не копировать меню приложения |
| Отмеченные узлы и смена направления | Themes/Search.razor 38–103, Membership.razor 19–94 и .razor.cs 173 далее | Отдельный набор отмеченных, разные представления пары, подтверждение изменения | Ширину дерева, наследование чужих прав, выбор скрытых ID |
| Небольшой модальный CRUD | src/Clayzor.App.Web.MedicalTests/Components/Pages/MedicalTestEditDialog.razor 7–96, 146–147 | ClayEditForm и вызов подтверждения с DialogOptionsEx | Ручной набор статики и прямые поля MudTextField |
| Внутренний стенд | tests/Clayzor.ThemeStudio/Components/Studio.razor, ThemeRequiredReview.razor | Варианты данных для проверки контролов | Демонстрационные CRUD, ShowAsync, образцы размеров как норму приложения |

## Минимальные конструкции Razor

Используй только подходящий фрагмент. Имена модели и обработчиков заменяются по месту.

```razor
<ClaySearchPage Title="@title">
    <Commands>@commands</Commands>
    <ChildContent>
        <ClayTreePanel TreeLabel="@leftLabel">
            <Tree>@filters</Tree>
            <Details>
                <div class="clay-search-results">@results</div>
            </Details>
        </ClayTreePanel>
    </ChildContent>
</ClaySearchPage>
```

```razor
<ClayEntityForm Loading="_busy">
    <Toolbar><ClayToolbar>@commands</ClayToolbar></Toolbar>
    <ChildContent>
        <ClayEditorFocusScope Label="@title" Ready="_ready" Inert="_busy">
            @fields
        </ClayEditorFocusScope>
    </ChildContent>
</ClayEntityForm>
```

Здесь commands, filters, results, fields — содержимое RenderFragment. Первый пример для экрана без меню. При HasMenu=true ClayPageHeader не выводит Commands. Подходящие команды размести в штатной панели. Во втором примере не добавляй одновременно внешнюю шапку с тем же EntityFormActions.
