# L03 — LocationForm и изменения Search

## Задача

Перенести `LocationForm.aspx`, команды Add/Edit/Close/Open дерева и интерактивные характеристики/территорию Search.

## Реализация

- Самостоятельный `ClayEntityForm`, `ClayToolbar`, одно `ClayTextBox` «Расположение», max 50, путь, Changed, применимые FORM-01–09. Черновик глобально отключён (`ClayDraft:Enabled=false`).
- Query `id`, `parentid`, `idpp`, `treeviewid`; окно через устойчивый `clayOpen`, обновление Search через общий refresh callback.
- Entities: чтение исходного снимка, sibling uniqueness, create/rename, close/open, WorkPlace/Office, territory.
- Не дублировать проверку прав перед write: её выполняют существующие SQL-триггеры. Проверить исходный snapshot и существование родителя; nested-set остаётся за БД. UI-права — только для доступности контролов.
- Корневой узел нельзя переименовать/закрыть. Закрытие/открытие требует ConfirmDialog с DragMode.Simple.
- Пять WorkPlace взаимоисключающи; Office/Server взаимоисключающи. При отсутствии UPDATE controls disabled; ошибка не выполняет success refresh.
- Территория — общий ClaySelect, advanced search Inventory, типы 1–5, откат значения при ошибке.

## Проверка

Characterization чистых правил: взаимоисключения, root denial, sibling duplicate, max length, stale snapshot. Реальные записи только на тестовых расположениях с активными триггерами; проверить создание, rename, закрытие/открытие, каждый тип и SQL-отказ прав. Повторный клик не должен создать дубль. Все SQL-ошибки — полный ClayErrorBar. Browser desktop/mobile, отмена без черновика и reconnect. `fn_БлижайшийПринтер` исправляет пользователь, в задачу не входит.
