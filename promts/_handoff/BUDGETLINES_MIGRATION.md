## BL01–BL12 · сдача после независимого ревью

Порт **5031** назначен через основной Launcher; 5030 сохранён за DocsSZ. Зарегистрированы `budgetlines.home` и `budgetlines.card`, URI bindings и рабочие return-пресеты. Актуальный PID сверять через `status --json`.

Опубликованы в `kimi`: BudgetLines `975b0c1`, Entities `782f49f`, DBSelect `ffc1767`, Controls.Tests `2f48c67`, Launcher `e0fc36e`. Чужие записи DocsSZ и остальные изменения Launcher сохранены.

На изначально пустой `localhost / Документы` подтверждены CRUD, Parent/автор, копирование потомков, reorder/reparent, legacy return=1/2/3, items 1/2/3, ACK, `BLineTreeTemplate`, Apply/OK и права. После тестов все созданные корни удалены через `BudgetLineDirectory`, осталось 0 корней. Временный `DS_doc` удалён из `web.config` до commit.

Независимое ревью нашло и подтвердило исправление расчёта DnD after вверх/вниз, пост-проверки SQL, серверной фильтрации родителей до TOP(50), точного GetById и Launcher presets. Повторный контрпример с пробелами в поиске родителя также исправлен и принят. Матрица ревью: 1053 случая reorder, 0 расхождений. Реальный Chrome: непустая ветвь 2 после 3 и обратно 3 после 2, итоговый DOM проверен.

Чистая копия опубликованного суперпроекта выявила старые gitlinks и зависимость трёх SQL-тестов от прежних ID; gitlinks исправлены отдельным коммитом, тесты создают собственные корни и повторно проходят на пустой базе.

Проверки: решение Debug — 0 ошибок; BudgetLine с `CLAY_BUDGET_TEST=1` — **34/34 PASS**; shared JS — **54/54 PASS**; contract — **44/44**; Launcher validate — 14 apps, warnings=[], scan — 70 forms/187 routes/137 matched. Прежний полный небраузерный набор: **5068 PASS, 11 FAIL, 1 skip**, все 11 — прежние Persons. Scan общего тестового репозитория показывает 5 прежних UI02 в Equipment/Inventory; домен BudgetLines имеет только REVIEW UI10.

Реестр `review.csv`: **36 PASS, 48 PARTIAL, 4 BLOCKED**. `sp_TreeSort` отсутствует и не создаётся. Не закрыты управляемый обрыв связи, отказ посередине копирования и чтение после commit; остальные PARTIAL перечислены в реестре. Полную миграцию по всем 88 критериям не объявлять принятой. Итог публикуется в #173 без merge, IIS и закрытия issue; ExpenseItems не начат.
