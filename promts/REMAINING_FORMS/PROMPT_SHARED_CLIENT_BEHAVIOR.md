# Промт: недостающее клиентское поведение общих компонентов Clayzor

При изменении формы и её приёмке применяй [FORM-01–09 и DR-01](../../docs/agents/forms.md).

**Задача исполнителю:** доведи общие компоненты Clayzor до необходимых сценариев legacy Inventory, установленных при анализе JavaScript проекта Styles, его серверных callers и текущих Clay-компонентов. Реализуй общую возможность один раз, затем подключи её в зависимых формах. Сохрани уже работающие современные контракты. Этот файл — самостоятельное shared-задание к 16 формам, а не дополнительная бизнес-форма и не разрешение перенести весь старый runtime.

**Цель качества:** построить более надёжную, удобную и поддерживаемую реализацию на архитектуре Clayzor. Соблюдай раздел 11 [COMMON](01_COMMON_RULES.md): бизнес-смысл и нужные пользовательские возможности сохраняются, доказанные дефекты устраняются, технические приёмы legacy заменяются штатными решениями. Подробность source audit не делает старый алгоритм эталоном кода; дефект текущего Clay-компонента также не является неприкосновенным контрактом. Исправляй общий источник проблемы с проверкой его consumers, не создавай локальную копию в каждой форме.

**Защита существующего Clayzor:** раздел 12 COMMON обязателен для каждой CL-задачи. Не изменяй принятые современные правила, defaults, права и существующие пользовательские сценарии ради совпадения с legacy. Отличие от старого кода не доказывает дефект текущего компонента. До общей правки составь карту действующих consumers и сохраняемых контрактов; после интеграции проверь их вместе с новой возможностью. Добавляй нужное расширение совместимо, а доказанный дефект исправляй без потери остальных сценариев. Заявление «сделано как в legacy» не оправдывает регрессию.

**DR-01.** Применяй [действующие правила черновиков](../../docs/agents/forms.md#загрузка-даты-и-черновики), раздел 13 COMMON и CL-02 ниже. Сохраняй несохранённый ввод живого экземпляра с учётом `ClayDraft:Enabled`. Серверный журнал операций запрещён.

Обязательные соседние документы: [01_COMMON_RULES.md](01_COMMON_RULES.md), [03_STYLES_CLIENT_AUDIT.md](03_STYLES_CLIENT_AUDIT.md), [00_ORCHESTRATOR.md](00_ORCHESTRATOR.md) и частные промты затронутых форм. Правила SQL, Employee, сохранения черновика, исходных ключей, прав и внешних операций из COMMON остаются обязательными. Параллельное исполнение распределяется оркестратором по отдельным CL-задачам и непересекающимся файлам.

**Срез исследования — 23.11.2026.** Styles: `fddc5a2157cf906402c50731e84cfa537abd7dba`; legacy Inventory: `12a6efae7eb310adec06a57f6d80b8d9e76985b4`; Clayzor superproject: `05f2fc7561bf2a5648cca7fce991be6e4c12cdb2`; Controls: `ea980be926ae975678314029ba5fc8aa68c675ba`. Остальные закреплённые сабмодули — в COMMON. Перед реализацией сравни актуальный HEAD и результат текущего агента EquipmentForm/Net: уже исправленные дефекты повторно не вноси. Исследование статическое; проверки браузера, БД, контактов и многопользовательского режима здесь не объявлены выполненными.

## 1. Реестр работ и границы ответственности

CL-ID используется в частных промтах, handoff и очереди интеграции. Статус «частично» означает конкретную недостающую семантику поверх существующего компонента. Наличие файла или underlying Mud-компонента само по себе не подтверждает весь сценарий; отсутствие wrapper-параметра тоже не доказывает отсутствие любой базовой функции MudBlazor.

| ID | Общая область | Текущее покрытие и нужная работа | Основные потребители |
|---|---|---|---|
| CL-01 | Окна, результат выбора, refresh и совместимость | Opener/геометрия и typed single bridge есть; исправить bool/Window, адресность и multiple; подтвердить legacy adapter | Finder, FinderTel, TerritorySearch, карточки и их callers |
| CL-02 | DR-01, временный черновик и восстановление связи | Ввод живого экземпляра, ключ в памяти, адресная очистка, защита от повторной команды | Все 16 форм по карте §3.6 и затронутые существующие формы |
| CL-03 | Завершение ввода, фокус, ошибки и hotkeys | Базовый Tab есть; нужен общий управляемый focus/commit/Enter-next и полевая валидация | Карточки; scanner LocationFact; фильтры отчёта |
| CL-04 | Клавиатура и служебные действия ClaySelect | Поиск/ID/AdvancedSearch/CreateItem уже есть; исправить доступность action rows, focus-within и прокрутку | Все фактические lookup/callers |
| CL-05 | Date-only, числа, radio и текст | Clay wrappers есть; определить недостающие управляемые контракты ввода и валидации | Duty, Modifications, PhoneCode, TerritoryForm, NumPool, SIM, SlBl |
| CL-06 | Диалоги и три исхода | Boolean ConfirmDialog недостаточен для Yes/No/Cancel; typed callbacks и корректный фокус | LocationFact; подтверждения записи/смены состояния |
| CL-07 | Grid: совместимость и изоляция | Большая часть возможностей уже есть; устранить static drag state, обеспечить IDs/keys и точную совместимость | Finder, FinderTel, TypeEquipmentMenu, NumPool, Maintenance, Modifications |
| CL-08 | Tree: multiple, поиск и клавиатура | Single/lazy/filter основа есть; отсутствуют подтверждённые сценарии multiple/empty-search/focus | TerritorySearch |
| CL-09 | Интерактивные карточки контактов | Обычный tooltip есть; общего эквивалента AJAX contact preview не найдено | NumPool, Maintenance, Modifications, Duty, LocationFact; реальные Changed |
| CL-10 | UTC-время и единый вывод | LocalTime/Changed уже считают offset даты; DynamicGrid теряет часть семантики instant | Audit, metadata timestamps, отчёт, tooltip/print/export |
| CL-11 | Присутствие редакторов | Общий ключ сущности, проверенные права и подписки по FORM-09. Без передачи полей | Редакторы сохранённых сущностей, включая Beeline и PhonePoolAtribute |
| CL-12 | Lifecycle, storage, ресурсы и внешние границы | Использовать современные scoped-механизмы; исключить глобальные конфликты и перенос устаревшей инфраструктуры | Все изменяемые общие компоненты |

Классификация каждого из 32 JS-файлов и source→target доказательства находятся в AUDIT. Не добавляй jQuery/jstree/qtip/SignalR 2.x/Silverlight для выполнения этой задачи. Публичные API ниже описаны по смыслу: новое имя класса/метода сначала согласуется с правилами и существующими `Options`/`Settings`, а не выдаётся за уже существующий символ.

## 2. CL-01 — окно, адресный результат и совместимость

### 2.1. Существующая основа и подтверждённый дефект

Используй [ClayFormWindowService](https://github.com/Postnn/Clayzor.Lib.Web.Controls/blob/ea980be926ae975678314029ba5fc8aa68c675ba/Services/ClayFormWindowService.cs), [clayFormWindow.js](https://github.com/Postnn/Clayzor.Lib.Web.Controls/blob/ea980be926ae975678314029ba5fc8aa68c675ba/wwwroot/js/clayFormWindow.js), [ClaySelectAdvancedSearchService](https://github.com/Postnn/Clayzor.Lib.Web.Controls/blob/ea980be926ae975678314029ba5fc8aa68c675ba/Services/ClaySelectAdvancedSearchService.cs) и [claySelectAdvancedSearch.js](https://github.com/Postnn/Clayzor.Lib.Web.Controls/blob/ea980be926ae975678314029ba5fc8aa68c675ba/wwwroot/js/claySelectAdvancedSearch.js). Сервис одиночного выбора уже различает пользовательскую отмену/null и lifetime `OperationCanceledException`, восстанавливает сущность через data source и чистит pending request. В текущем JS advanced search ожидает Window от `clayOpen`, тогда как opener возвращает boolean. Исправь общий внутренний bridge, сохранив работающих публичных boolean-потребителей; смена возвращаемого типа без миграции consumers недопустима.

Раздели ключ сохранённой геометрии, экземпляр окна и идентичность запроса выбора. Совпадение `formKey`/pathname не даёт права переиспользовать dirty-карточку другого ID или передать результат другому selector. Нужна явная политика повторного открытия: фокусировать совпадающий контекст либо создать отдельный request/window; не заменять контекст несохранённого окна молча. Учитывай PathBase, кодирование query, допустимые внешние `URI_*`, popup blocked, закрытый parent и изменившиеся размеры экрана.

Текущий opener обращается к `child.opener` и `child.addEventListener('beforeunload', ...)` вне защиты доступа. Для нового или повторно используемого Window внешнего origin доступ к DOM/событиям/геометрии может быть ограничен. Обработай это безопасно: успешно открытая внешняя карточка не превращается в ошибку всей команды; callback/geometry/close-tracking выполняются только поддерживаемым для этого origin способом. Не обходи same-origin ограничения. Это риск по исходнику, browser exception при анализе не воспроизводился.

### 2.2. Современный канал

Для каждого запроса фиксируй допустимые origin, конкретный child/source, requestId, caller и тип ключа. Обрабатывай результат ровно один раз; после завершения/отмены/dispose удаляй обработчики, таймеры и регистрацию. Старая вкладка, повторный message, неверный тип/чужой source/origin не меняют значение. `postMessage('*')`, произвольный callback-code и доверие к возвращённой подписи недопустимы. Ключ загружается через разрешённый resolver с повторной проверкой существования/прав; типы строковых, составных и целочисленных ключей не смешиваются.

Single и multiple должны иметь явный различимый результат. **Отмена сохраняет старое значение; подтверждённый пустой multiple-результат очищает выбор.** Закрытие окна, успешный result и отмена ожидания caller — разные события. Финальное физическое закрытие child не является единственным признаком успеха. Для single не превращай пустой ключ в ID=0. Для multiple зафиксируй валидацию каждого ID, уникальность и детерминированный порядок, лимиты по реальному сценарию, поведение частично недоступных записей без молчаливой подмены выбора.

Refresh после дочерней карточки адресуется конкретному живому caller: обновить сохранённую сущность/табличную часть, сохранить несохранённые поля родителя, фильтр, выделение и scroll где применимо. Глобальный reload родителя не заменяет refresh. Не меняй правило максимум одного DynamicGrid на страницу ради нескольких регистраций refresh.

### 2.3. Доказанные legacy-каналы

Основа: [v4_returnValue / v4_returnValueArray / v4s_setSelectedValue](https://github.com/KescoDev/Styles/blob/fddc5a2157cf906402c50731e84cfa537abd7dba/js/Kesco.V4.js), [ReturnDialogResult](https://github.com/KescoDev/Kesco.App.Web.V4.Inventory/blob/12a6efae7eb310adec06a57f6d80b8d9e76985b4/Kesco.Lib.Web.Controls.V4/Common/ReturnDialogResult.cs), [DialogResultHandler](https://github.com/KescoDev/Kesco.App.Web.V4.Inventory/blob/12a6efae7eb310adec06a57f6d80b8d9e76985b4/Kesco.Lib.Web.Controls.V4/Handlers/DialogResultHandler.cs), [Kesco.Dialog](https://github.com/KescoDev/Styles/blob/fddc5a2157cf906402c50731e84cfa537abd7dba/js/Kesco.Dialog.js) и [старый script.js](https://github.com/KescoDev/Styles/blob/fddc5a2157cf906402c50731e84cfa537abd7dba/script.js). Совместимость требуется для реально оставшихся callers; новый postMessage не понимается старой страницей автоматически.

| Канал | Установленный контракт | Требование к совместимости |
|---|---|---|
| `mvc=1/4` | Single сериализуется как массив `[{value:id,label:name}]`; multiple — массив записей. Hidden form `mvcDialogResult` POST в callbackUrl, поля value/escaped/control/multiReturn; callbackKey задаёт caller/form | Сохранить точную схему и адресность через узкий проверенный adapter; не строить URL/метод из недоверенного ввода без проверки |
| `return=1/2` и callbackKey | V4 advanced search передаёт control, IDPage/callbackKey, callbackUrl и single/multiple режим | Значение режима не является бизнес-ID; correlation живёт только в пределах актуального caller |
| Пустой массив multiple | Кнопка Save дерева без проверки непустоты вызывает `v4_returnValueArray([])`; handler не считает JSON `[]` отменой; `v4s_setSelectedValue` сначала очищает multi, затем добавляет элементы | `Accepted([])` и Cancel различать; пустой Save — доказанный сценарий очистки выбора |
| Cookie fallback | `DlgRez`, `RetVal`, `ParentAction`, `window.returnValue`; U+001E между записями, U+001F между value/label; legacy escape/unescape, `ParentAction=0` у V4 | Только для подтверждённого внешнего caller; ограничить конкуренцию канала, проверить кириллицу/кавычки/`+&%`/разделители и точное декодирование |
| V3 DialogPage | showModalDialog + cookies, ParentAction 1 submit/2 close, ReadCookieIds распознаёт также `%1E/%1F` | Не эмулировать весь IE runtime; отдельная совместимость или явная миграция конкретного caller |
| Window manager | selectEntity вызывает callback только для массива; openPopup хранит GET/POST context; closeDialogEx парсит result/удаляет registry, но собственный child.close закомментирован | Не смешивать тип payload, transport context и управление окном; не считать любой close успешным возвратом |

`Kesco.Dialog.closeAll()` фактически отключён немедленным `return`; его вызов на unload тоже закомментирован. Не добавляй массовое закрытие всех дочерних окон как «восстановление legacy». Cookie-результат пустого выбора и внешние GET/POST callers требуют проверки их фактического декодера; доказанный MVC4 сценарий не доказывает все внешние варианты.

### 2.4. Приёмка

Два одновременно открытых selectors, повторное открытие того же, popup blocked, пользовательское закрытие, caller dispose, late/duplicate/forged message, строковый и составной ключ, Unicode, успешный single, successful empty multiple, Cancel после изменения checkbox и parent draft после child save. Проверить существующих boolean-consumers opener и реальный legacy caller там, где объявлена совместимость. Unit-тест десериализатора не заменяет browser-проверку source/Window/blur/close.

## 3. CL-02 — черновик, команды и восстановление после сбоев

**Обязательный результат DR-01** — временный черновик действующего экземпляра с учётом режима приложения. [Действующий контракт](../../docs/agents/forms.md#загрузка-даты-и-черновики), раздел 13 [COMMON](01_COMMON_RULES.md) и G0.6 [оркестратора](00_ORCHESTRATOR.md) задают этап 1. Он охватывает применимый ввод каждой формы, включая критерии поиска и вложенные редакторы.

### 3.1. Сохранить полезное поведение и расширить гарантию

Legacy [Kesco.V4](https://github.com/KescoDev/Styles/blob/fddc5a2157cf906402c50731e84cfa537abd7dba/js/Kesco.V4.js) использует общий XHR, XML/JS patching, `v4_stopAsyncEvent`, dirty/validate flags и `v4_dropWindow`; [Kesco.wait](https://github.com/KescoDev/Styles/blob/fddc5a2157cf906402c50731e84cfa537abd7dba/js/Kesco.js) возвращает фокус с учётом overlay. Современный компонент сохраняет запрет повторной команды, доступную отмену и пользовательскую работу через состояние конкретной формы/операции.

Страницы Inventory уже имеют `NavigationLock`/IsModified; [ClayEntityForm](https://github.com/Postnn/Clayzor.Lib.Web.Controls/blob/ea980be926ae975678314029ba5fc8aa68c675ba/Components/Form/ClayEntityForm.razor) сам является layout. Сохрани действующие guards, расширив их совместимым общим механизмом. Legacy beforeunload зависит от `isAsk`, changed и validate; невалидная dirty-форма не должна терять защиту. Dirty учитывает radio/checkbox, скрытый draft и дочерние наборы; возврат к исходным значениям снимает dirty только при отсутствии других незавершённых изменений/операций.

Для редактора применяй `ClayEditorCancelChoice` по FORM-01. Различай `Continue`, `CloseWithoutSaving` и `ResetAndStay`. Escape и крестик вопроса сохраняют ввод. «Обновить» выполняет сверку без сброса. Решение об отмене одной области не затрагивает соседние редакторы, ввод следующей ревизии или уже отправленную операцию. Для выбора из списка, остановки операции и подтверждения бизнес-действия действуют их собственные контракты.

G0.4 и G0.6 согласуют общий reconnect и жизненный цикл ввода. После успешного SQL health-check сохраняй живой документ, если есть несохранённый ввод. Шифротекст в IndexedDB не разрешает forceLoad, так как ключ останется в памяти прежнего документа. Полная загрузка при dirty требует явного решения с предупреждением. Сохрани проверку прав и общий error handler. Ошибка соединения не доказывает отсутствие записи.

При перезапуске IIS проверь восстановление связи в живом документе отдельно от полной загрузки. Новый документ без прежнего ключа начинает с БД. Не повторяй отправленные команды.

### 3.2. Общий контракт состояния и захват последнего ввода

Согласуй версионируемый DTO с явным составом полей; имена новых API не выдаются за уже существующие. Не сериализуй целиком Entity, EditContext, DOM, circuit, делегаты или Task. В данных отдельно представлены:

- доверенная область приложения/пользователя, тип формы и устойчивый `draftId`; исходный типизированный ключ, режим new/edit, допустимый parent context;
- исходный snapshot для сравнения, текущие типизированные значения, **raw input** незавершённых/невалидных полей и неподтверждённый текст lookup отдельно от выбранного ID;
- добавления, изменения и удаления дочерних строк, скрытые пользовательские значения и черновик открытого диалога; стабильные ключи строки с учётом вида связи;
- монотонная ревизия, версия формата, версия исходных данных при наличии доменной поддержки, сведения о надёжно записанной ревизии;
- состояние команды в живом редакторе для защиты от повторного запуска. Сохранённое `confirmed/running/busy` не является разрешением выполнить её снова.

Клиентский захват ввода работает при недоступном SignalR и до серверного blur/change/парсинга. Последний символ, paste, autofill, IME, снятие последнего checkbox, пустая строка и неполная дата сохраняются без ожидания успешного server callback. UI, который продолжает принимать ввод во время разрыва, обязан сохранять и этот ввод. Готовая server model и `await` вызова JS из живого circuit сами по себе не закрывают этот сценарий.

Раздели захват, подтверждённую запись черновика и синхронизацию на сервер. Debounce/пакетирование допустимы, когда ещё не отправленная часть уже защищена от заявленных сбоев. Не допускай тихой потери последних N секунд. На восстановлении raw input не округляется и не заменяется последним валидным значением. Повторное подключение компонентов не создаёт дублей listeners; input capture не меняет существующие правила Select/validation/hotkeys. Интеграцию общих input-файлов проводит назначенный владелец вместе с CL-03/04/05.

### 3.3. Хранилище, идентичность, защита и обновление

Сервер генерирует случайный AES-256 ключ после доверенной аутентификации и проверки доступа (включая Kerberos/NTLM). Передача защищена и не кешируется. Браузер импортирует неэкспортируемый AES-GCM CryptoKey и держит его только в RAM. Краткий reconnect и повторная проверка пользователя не меняют ключ живого контекста. Шифротекст в IndexedDB принадлежит приложению, пользователю, форме, сущности и конкретному экземпляру. Две вкладки и дочерние редакторы освобождают только своё владение. F5, полный reload и новый запуск браузера не получают прежнего ключа, серверного escrow нет.

Перечисли поля и способ защиты. Секреты не помещай в черновик, URL, логи или телеметрию. Клиентский payload проверяй по формату, лимитам, владельцу и текущим правам. Parent request не возрождает старый Task/callback. New/mutable key сохраняют идентичность экземпляра до подтверждённого принятия нового ключа.

Новая схема отличает живые legacy-контексты и остатки. Сохраняй оригинал до подтверждённой миграции, проверяй изменение полей/enum и параллельную работу вкладок. Исторические snapshots команд рассматривай как unresolved при отсутствии серверного доказательства. Legacy-ключи допустимы только в переходном обработчике. Удаление адресное, никакого широкого clear по приложению, сущности или пользователю.

### 3.4. Восстановление без перезаписи и повторных действий

В действующем экземпляре привяжи восстановление к его контексту и текущим правам. Загрузи необходимые справочники и свежую серверную версию, сохрани исходный baseline, примени raw после DOM/readiness. При конкурентном изменении/удалении или смене прав оставь ввод для предметной сверки. Каталога и кнопок открытия прежнего черновика нет.

Rehydrate присваивает состояние без replay бизнес-handlers выбора, сохранения, подтверждения или смены режима. Не создаёт дочернюю связь NumPool, не запускает ConfirmEq/scan auto-click, DnD-write, INSERT выполнения Maintenance, SlBl-процедуру, формирование отчёта или новый Ping-loop. Последний незавершённый диалог возвращает пользовательский ввод и контекст, но сохранённое «Да» не считается новым согласием. Read-only критерии и выделение не отправляют результат родителю автоматически.

Выполняй SQL в штатной транзакции. При исключении покажи ошибку, сохрани ввод и не пытайся установить исход дополнительным SELECT. Не записывай серверные попытки, квитанции или журнал команд. Для внешней АТС допустимы только локальные отметки этапов по DR-01.

Для Save/Apply зафиксируй принятую ревизию R и области. Обнови baseline/реальный ключ только для принятой части, сохрани ввод R+1. Штатное закрытие блокирует новый и поздний autosave, дожидается физического удаления записей и backup экземпляра, очищает его указатель и освобождает владение RAM-ключом. Ошибка удаления позволяет повторить cleanup без SQL/АТС. Закрытие дочернего редактора сначала принимает или отменяет его ввод, затем очищает его записи и сохраняет ввод родителя. При ResetAndStay сперва получи свежую baseline, для новой записи восстанови defaults без INSERT. Продолжение оставляет контекст живым.

Потерянный ответ не разрешает повторный INSERT, переименование или внешний вызов. Сохрани локальный контекст и покажи ошибку. Дальнейшие действия зависят от явного решения пользователя и предметного контракта.

### 3.5. Команды, статусы и отказ самого хранилища

Различай clean/dirty/validating/saving/running/failed/outcome-unknown/disposed и сохранность ввода. Если форма показывает статус сохранения ввода, подтверждай его только после записи соответствующей ревизии в IndexedDB действующего экземпляра. Статус записи в рабочую БД подтверждается отдельно.

Перед бизнес-командой заверши и валидируй влияющий на неё ввод, повторно проверь права, отметь operation in-flight и не допускай второй write от click/Enter/F2. Stop/Cancel/dispose не блокируются невалидным полем и не выполняют скрытую бизнес-команду. Busy привязан к конкретному запросу/окну; поздний ответ не разблокирует другой запрос. UI Cancel не доказывает откат уже принятой записи.

При quota/disabled storage/ошибке шифрования оставь поля на форме и не показывай ложную сохранность. Disconnect и технический Dispose не закрывают экземпляр. Автоматический forceLoad при dirty запрещён даже после сохранения шифротекста. При явной полной перезагрузке предупреди о потере несохранённого ввода.

### 3.6. Применимость ко всем 16 формам

Эта карта дополняет частные промты и задаёт состав восстановления. Она не вводит фиктивный CRUD на экран выбора/отчёт. Значения повторно проверяются по текущим правам и предметным ограничениям; read-only реквизиты и результаты перечитываются, не подменяя пользовательский ввод.

| Форма | Сохраняемая пользовательская работа | Особая граница восстановления |
|---|---|---|
| [Finder](_DONE/PROMPT_Finder.md) | Контекст `teltype/station/socket/employee/telid`, фильтры, сортировка/страница, активный составной `PhoneEquipmentKey` с nullable connection ID | Проверить актуальный caller и exclusions; старый requestId не возрождает callback; результат не отправлять автоматически |
| [FinderTel](_DONE/PROMPT_FinderTel.md) | `fLocation/fEmployee/fTypeEquipment/fMainNumber/fEquipment`, согласованные exclusions, пользовательские фильтры/выделенный телефон | Родитель мог изменить допустимость выбора; связь принадлежит draft EquipmentForm, её не создавать при восстановлении |
| [TypeEquipmentMenu](_DONE/PROMPT_TypeEquipmentMenu.md) | Выбранный тип, настройки списка и грида моделей, контекст `CLID=87` | Восстановить тип до моделей и сохранить `codetype`; создание/удаление не запускать; draft ModelEquipmentForm восстанавливается отдельно |
| [SIM_FMTN](PROMPT_SIM_FMTN.md) | New/edit, **OriginalPrefix и DraftPrefix отдельно**, короткий номер, описание, original/parent context; ведущие нули | После неизвестного rename выяснить исход по старому/новому ключу; отсутствие старого ключа не разрешает повторный INSERT |
| [BeelineParams](PROMPT_BeelineParams.md) | ID договора, выбранный Windows TimeZone key, email, original полей | Read-only реквизиты перечитать; default timezone/загрузка не затирают выбор и незавершённый email; UPDATE не повторять |
| [PhonePoolAtribute_form](PROMPT_PhonePoolAtribute_form.md) | PoolId + строковый Type, режим значения, `tbValue` и исходное значение. Пустая строка тоже ввод | Отсутствие доступа к родителю не означает отсутствие значения. Сохраняй изоляцию полей и присутствие по полному ключу |
| [NumPool](PROMPT_NumPool.md) | Шапка: номер, ёмкость, InpFor/InpTo, raw Ctrl, Descr; **четыре набора** подключений/лиц/сотрудников с Private/телефонов, originals и удалённые строки; текущие selectors/Private | Rehydrate не вызывает новое Select-событие и не сбрасывает Private; разные типы связи не смешивают одинаковые ID; сверка unknown Save касается всего aggregate |
| [PhoneCodeEntity_form](PROMPT_PhoneCodeEntity_form.md) | Original key/режим, TerritoryId и lookup text, строковый код, raw AreaCodeLength, тип связи, комментарий/original | Не терять `001`, не округлять неверный ввод; default/areaid не перезаписывает восстановленную территорию; unknown INSERT сверяется |
| [TerritorialEntity_form](PROMPT_TerritorialEntity_form.md) | ID/режим, фиксированный Parent при создании, notification context отдельно, девять полей с raw nullable ОКСМ/original; применимые настройки списка кодов | Initializer не очищает ОКСМ; `parentId` уведомления не подменяет Territory.Parent; сохранённые дочерние коды перечитать без повторного Save |
| [TerritorialEntity_search](PROMPT_TerritorialEntity_search.md) | Return mode, root/CLID, поиск/условия, **active отдельно от checked IDs**, включая пустой набор, single-path state, ShowData/splitter/grid | URL selectedids не заменяют восстановленный выбор; Accepted([]) не равно Cancel; неизвестный исход DnD Parent/L сверить, не replay |
| [Maintenance](PROMPT_Maintenance.md) | Пользовательские фильтры/grid state, контекст открытого вопроса; отдельный snapshot отправленной операции | Нет обычного редактируемого business draft; восстановленный вопрос не означает «Да»; INSERT выполнения не повторять, сроки перечитать |
| [Modifications](_DONE/PROMPT_Modifications.md) | Тип периода, обе даты с raw input, selected table IDs **включая пустой набор**, EmployeeId/lookup text; параметры прежнего результата отдельно | Defaults «сегодня/все» не затирают критерии; «Сформировать» автоматически не нажимать; SQL definitions не сохранять как клиентский draft |
| [PingHost](PROMPT_PingHost.md) | Host/context, ограниченный журнал с ID запуска, состояния остановлен/ошибка/прерван | Подтверждённый initial autostart остаётся при новом открытии. При восстановлении живого экземпляра прерванный запуск не возобновляется по Running=true |
| [duty_form](PROMPT_duty_form.md) | Дата-ключ/режим, planned/actual employee, явный radio или отсутствие выбора, checkbox отгула/закрытия, raw DateOff, original и скрытый draft | Не подставлять новый DateOfNextDuty и не считать inferred ClosedType=3 выбором; пересчитать eligibility после полуночи/чужого закрытия; unknown межбазовый Save не повторять |
| [LocationFact](_DONE/PROMPT_LocationFact.md) | LocationId/фильтр/IT/scanner flags, scan/lookup text, EquipmentId; dialog snapshot EquipmentId+LocationId, Broken, полный Notes до 500, этап вопроса | Rehydrate не запускает ConfirmEq/auto-click/перемещение; readonly реквизиты перечитать; очередь сканов, если уже есть, остаётся неподтверждённой, создавать её ради recovery не требуется |
| [SlBl_form](PROMPT_SlBl_form.md) | Address, nullable selectedKind 0/1, точные Text до 7950 и OriginalText, lookup text; неизменяемый snapshot отправленной операции | Пустой Text — намеренная очистка; defaults не затирают radio/текст; долгую процедуру не повторять, сначала проверить неизвестный/частичный результат |

### 3.7. Обязательная проверка DR-01

Проверяй в разрешённом тестовом окружении и на интегрированной версии. Не перезапускай чужой рабочий IIS/production. Начни с простой карточки, затем составного NumPool, диалога LocationFact/сценария SlBl и затронутых существующих consumers; подключение каждой формы подтверждается отдельно. Один пилот не доказывает сохранность всей платформы.

| Сценарий сбоя/граница | Что должно быть доказано |
|---|---|
| Ввод последнего символа без blur, paste/IME, invalid date/number и разрыв до server callback | В новом подключении восстанавливается фактический ввод, включая ещё не распарсенный текст и выбор, принятый UI во время разрыва |
| Краткий network loss; SQL timeout с немедленным успешным health-check | Reconnect сохраняет документ и ввод, автоматический forceLoad с dirty заблокирован, повтор write исключён |
| Перезапуск IIS и технический Dispose | Живой документ сохраняет локальный ввод. Автоматического повтора команды нет |
| Deployment, F5, полная перезагрузка | Новый документ начинает с БД, без выдачи прежнего ключа и каталога |
| Hidden fields, дочерние add/edit/delete, новый объект без PK, mutable key | Восстановлены все части, baseline и исходная идентичность; нет «воскрешённых» удалённых строк и потери неизвестного результата rename/INSERT |
| Два пользователя, две вкладки, duplicate tab, re-auth | Нет выдачи чужих данных/перезаписи; восстановление владельца сохраняется, текущие права проверены |
| Выдача ключа и чувствительный ввод | Проверены анонимный отказ, Kerberos/NTLM и стабильность ключа живого экземпляра. Ключ и его восстановимый эквивалент отсутствуют в долговечном browser storage, секреты отсутствуют в черновиках, URL и логах |
| Quota/отказ storage/ошибка расшифровки/неизвестный формат | Нет ложного «сохранено», стирания ввода или перезаписи единственной копии; рабочий путь защиты/восстановления проверен |
| Бизнес-команда отправлена, ответ потерян | Ошибка видна. Ввод сохранён. Нет автоматического повтора SQL или АТС и дополнительного SELECT для доказательства исхода |
| Новый ввод во время Save/Apply, штатное закрытие, поздний autosave, отказ delete | Принята только отправленная ревизия. Штатное закрытие удаляет записи/указатель экземпляра, поздняя запись их не возвращает. Сбой удаления позволяет безопасно повторить cleanup |
| БД/права/справочник изменились во время простоя | Конфликт не маскируется новым baseline/defaults; ввод сохранён, недоступное действие не выполняется |

Проверь dirty+invalid, повторный Apply, последний символ без blur, Cancel/Stop, scoped cleanup родителя/ребёнка и реальные EquipmentForm/Tel/Net совместно с владельцами. При недоступном стенде укажи конкретные сценарии, которые остались непроверенными. Докажи границу аварийной уборки без гарантии выполнения unload.

### 3.8. Что передать владельцам форм

Передай общий API/версию и совместимость, таблицу полей/raw/children/baseline/operation для каждой формы, режим черновиков и границы восстановления, область ключей/защиту, миграции и политику удаления, фактические результаты трёх типов сбоев и перечень затронутых существующих consumers. Форма подключается через общий контракт, без шестнадцати отдельных систем autosave. UI показывает восстановление простыми словами; внутренние circuit/storage подробности остаются в техническом handoff.

## 4. CL-03 — commit, переход фокуса, ошибки, команды

Доказанная цепочка: legacy `NextControl` → renderer `nc`/handlers → `v4_ctrlChanged`/`v4_setFocus2NextCtrl` → `Kesco.focusNextCtrl`. Источники: [Control](https://github.com/KescoDev/Kesco.App.Web.V4.Inventory/blob/12a6efae7eb310adec06a57f6d80b8d9e76985b4/Kesco.Lib.Web.Controls.V4/Control.cs), [TextBox](https://github.com/KescoDev/Kesco.App.Web.V4.Inventory/blob/12a6efae7eb310adec06a57f6d80b8d9e76985b4/Kesco.Lib.Web.Controls.V4/TextBox.cs), [Select](https://github.com/KescoDev/Kesco.App.Web.V4.Inventory/blob/12a6efae7eb310adec06a57f6d80b8d9e76985b4/Kesco.Lib.Web.Controls.V4/Select.cs), [v4t_keyDown / v4_ctrlChanged](https://github.com/KescoDev/Styles/blob/fddc5a2157cf906402c50731e84cfa537abd7dba/js/Kesco.V4.js), [focusNextCtrl](https://github.com/KescoDev/Styles/blob/fddc5a2157cf906402c50731e84cfa537abd7dba/js/Kesco.js). Проверь действующие `ClayEditorFocusScope` и `clayEditorFocus.js` до изменения навигации. Сохрани штатный Tab.

Добавь минимальный общий контракт стабильного поля/ссылки, `FocusAsync` или эквивалента, успешного commit, next-target, адресных ошибок и фокуса первого ошибочного поля. Используй существующую MudForm/EditContext основу по правилам Controls; не создавай параллельную систему валидации. Server validation остаётся обязательной. Пользовательский невалидный текст хранится до исправления, даже если legacy TextBox/Number возвращали OriginalValue.

Семантика последовательности: input/paste/autofill/IME → актуальная модель → завершённый commit → валидация → одна команда либо переход фокуса. Keyup не является единственным источником изменений. Enter в textarea остаётся переводом строки; composition Enter не исполняет команду; модификаторы и стандартный Tab сохраняются. Popup/диалог/редактируемая ячейка получают приоритет перед горячей клавишей формы. Отсутствующий/скрытый/disabled next-target обрабатывается безопасным конечным fallback; нет бесконечной рекурсии и глобального перехвата Tab.

Порядок ввода для SIM — Prefix → Short → Description, для PhoneCode — Territory → Code → Length → Type → Comment. У Territory проверь девять полей, у NumPool — шапку и возврат в нужный список. Сохрани повторное сканирование LocationFact Equipment → Equipment. Не переноси отсутствующие цели `efNameInternEngAlt` у NumPool и `btnConfirm` у Duty. По FORM-07 после последнего поля Enter не переводит фокус на Save. Общий порядок Tab и явные команды сохраняются.

[clayFocusElement](https://github.com/Postnn/Kesco.App.Web.Inventory/blob/b3da274962c3c0811f71fbfe196f188ed3b5f659/wwwroot/js/app.js) сейчас повторяет requestAnimationFrame до видимости без timeout/isConnected/dispose. В общем focus-механизме нужен ограниченный отменяемый запрос, проверка актуального owner/диалога и остановка после удаления узла. Поздняя загрузка, закрытый popup и завершившийся wait не крадут фокус у нового диалога; восстановление фокуса не активирует другую вкладку без причины.

Legacy F1 действует только при заданной help URL; F2 вызывает `v4_save`, Insert без модификаторов — `v4_insert`, сами handlers по умолчанию пусты. В найденном Inventory они привязаны не ко всем формам. **Не назначай F2/Insert каждой из 16 форм автоматически.** Дай форме явную карту разрешённых команд; keyboard и toolbar используют один guard/handler. Hidden/disabled/forbidden команда не выполняется. Escape закрывает сначала активный popup/dialog согласно его контракту, а не сразу форму/черновик. Alt/Ctrl/Meta-сочетания не переопределяются случайно.

Приёмка в браузере: last character+Save, вставка длинного текста, IME, Enter в textarea/Select/dialog, Tab/Shift+Tab, поле с ошибкой, disabled/hidden/missing target, сканирование серией, закрытие до отложенного focus, переключение в новый modal, два экземпляра формы. Проверить ровно один бизнес-вызов на одну принятую команду.

## 5. CL-04 — ClaySelect: сохранить работающую основу и дополнить клавиатуру

Прочитай [Select AGENTS](https://github.com/Postnn/Clayzor.Lib.Web.Controls/blob/ea980be926ae975678314029ba5fc8aa68c675ba/Components/Select/AGENTS.md), [Razor](https://github.com/Postnn/Clayzor.Lib.Web.Controls/blob/ea980be926ae975678314029ba5fc8aa68c675ba/Components/Select/ClaySelect.razor), [Interaction](https://github.com/Postnn/Clayzor.Lib.Web.Controls/blob/ea980be926ae975678314029ba5fc8aa68c675ba/Components/Select/ClaySelect.Interaction.cs), [code-behind](https://github.com/Postnn/Clayzor.Lib.Web.Controls/blob/ea980be926ae975678314029ba5fc8aa68c675ba/Components/Select/ClaySelect.razor.cs) и [JS](https://github.com/Postnn/Clayzor.Lib.Web.Controls/blob/ea980be926ae975678314029ba5fc8aa68c675ba/wwwroot/js/claySelect.js). Поиск по Enter/blur, typed ID отдельно от text, resolver, auto-single/exact, HasMore, backup по Escape, Required, cancellation/version, AdvancedSearch/CreateItem/ViewItem, mouse-down защита и позиционирование уже существуют. Не включай их повторную разработку в оценку как полностью отсутствующие функции.

Подтверждённый gap: `_activeIndex` охватывает только `_results`; AdvancedSearch/CreateItem расположены отдельными buttons; Tab и blur сразу закрывают popup. У мыши есть preventDefault на mousedown, устойчивого keyboard focus-within пути к служебным действиям исходник не задаёт. Также JS не обеспечивает отдельную прокрутку active row.

Обеспечь достижимость разрешённых действий с клавиатуры при zero results, обычных results и HasMore; не включай status/disabled rows как выбираемые. Допустим согласованный action-row контракт или корректные focusable buttons, но они не должны исчезать при внутреннем переходе фокуса. Закрытие происходит при реальном выходе из компонента/отмене. Активная строка/кнопка остаётся видимой; стрелки не прокручивают страницу вместо popup. ARIA и focus сохраняют смысл combobox/listbox; не объявляй button обычным data item с выдуманным ID.

Сохрани намеренные современные правила: AutoSelectSingle/Exact только для непустого запроса по Enter/blur, не по кнопке списка; hover не меняет keyboard index; редактирование Clearable очищает текущий ID с backup для Escape, Cleared означает подтверждённую очистку; ReadOnly/Disabled запрещают ViewItem. Если legacy readonly lookup предоставлял разрешённую ссылку на карточку, сделай отдельный drilldown/представление или согласованную явную опцию с прежним default, не снимай ReadOnly и не обходи права.

В прикладных формах промежуточный null/неподтверждённый text/rollback Escape не создаёт/удаляет связь и не запускает SQL. NumPool добавляет связь только по принятому выбору, сохраняет Private и возвращает фокус; выбранный ID проверяется в актуальном контексте. Лимиты 100/101 из конкретной формы не заменяются молча default MaxItems8. Старый ответ поиска не сбрасывает новый выбор и не открывает уже закрытый popup.

По FORM-07 переход выполняется один раз после принятия значения. Отказ, Escape, промежуточный множественный выбор и программное восстановление не запускают переход. После асинхронного ответа проверь поколение и активную область ввода.

Приёмка: arrows/Enter/Tab/Shift+Tab/Escape, zero/one/many/HasMore, только Advanced/только Create/оба, длинный popup, click list button, hover versus keyboard, ReadOnly/Disabled, очищенный text и Escape, поздний resolver/search, открытие child клавиатурой и адресный возврат с CL-01. Проверить existing Select consumers, не только новый демонстрационный компонент.

## 6. CL-05 — текст, числа, даты, период и radio

[Datepicker](https://github.com/KescoDev/Styles/blob/fddc5a2157cf906402c50731e84cfa537abd7dba/js/Kesco.Datepicker.js), `v4_string2Date/v4_dateFormat/v4tm_*` в [V4](https://github.com/KescoDev/Styles/blob/fddc5a2157cf906402c50731e84cfa537abd7dba/js/Kesco.V4.js), [Number](https://github.com/KescoDev/Kesco.App.Web.V4.Inventory/blob/12a6efae7eb310adec06a57f6d80b8d9e76985b4/Kesco.Lib.Web.Controls.V4/Number.cs), [ClayDatePicker](https://github.com/Postnn/Clayzor.Lib.Web.Controls/blob/ea980be926ae975678314029ba5fc8aa68c675ba/Components/Form/ClayDatePicker.razor) и [ClayNumber](https://github.com/Postnn/Clayzor.Lib.Web.Controls/blob/ea980be926ae975678314029ba5fc8aa68c675ba/Components/Form/ClayNumber.razor) задают разные уровни контракта. Сохрани типы/ограничения полей из частных промтов и подтверждённой SQL-схемы.

### 6.1. Текст и число

Телефон, префикс, строковый ключ и код с ведущими нулями остаются строками. Required/MaxLength и regex повторяются на сервере; SIM_FMTN использует .NET TextBox.Validation, а не доказанную JS-маску. При ошибке показывай понятное сообщение и сохраняй ввод. Textarea newline, paste/IME, whitespace и точные ограничения длины проверяются с реальным Save.

ClayNumber уже nullable decimal с min/max/step/precision. Отображение `Precision=0` не гарантирует integer: PhoneCode.AreaCodeLength и Territory.OKCM должны пройти предметную проверку целочисленности/диапазона. Для NumPool.Ctrl сначала подтвердить SQL-тип — выводить его из строкового binder/format нельзя. NULL и 0 различаются по форме; дробь/overflow не округляются молча. Проверить разделитель ru/en, paste, отрицательные/граничные значения и ошибку перед Save.

Radio/dropdown работают с типизированным допустимым значением; keyboard и mouse вызывают одну принятую смену. Dirty включает radio и скрытый draft. Программная инициализация/перечитывание не создаёт второй write и не открывает подтверждение от одного render. Смена вида SlBl и подтверждения Duty остаётся предметной логикой формы, общий компонент только передаёт событие корректно.

### 6.2. Date-only и период

Legacy parser принимает разделённые/компактные 3/4/5/6/8 цифр, недостающие части берёт из клиентской текущей даты, двухзначный год >50 относит к 1900-м, остальные двухзначные — к 2000-м; ограничивает 1900–2078. Неверная дата затем превращается в пустую строку. Datepicker задаёт понедельник, выбор соседних дней, month/year selectors, `dd.mm.yy`, Today с commit/переходом; имеются ru/en/et/de/it/fr локали и отдельный month-only режим. Наличие старой детали не делает её хорошим глобальным DB-ограничением.

В ClayDatePicker календарь, Editable/Clearable, min/max, nullable DateTime и формат уже есть. Зафиксируй и реализуй недостающий **управляемый** контракт: принятые компактные/неполные формы даты, culture, today/clear/commit, явная ошибка без уничтожения текста, фокус. Составь таблицу input→результат для 00/50/51, неполных дат и min/max; технический предел 2078 не переноси без обоснования поля. При отличии от legacy удобного ввода явно опиши принятое правило, не оставляй его случайной зависимостью от culture сервера.

Duty key/day off и границы периода Modifications — календарные значения. Они проходят round-trip без UTC-сдвига. Today использует определённый для поля источник даты; серверный default периода не заменяется произвольной браузерной датой. Проверить leap year, 31.04, границу суток/года, min/max, clear, повторное появление DateOff, изменение required и период start/end. PeriodTimePicker содержит серверную логику периодов/стрелок; функция `v4ptp_mouseOver` сама её не заменяет.

Month-only DatePicker и режим «месяц» PeriodTimePicker не равны. Редактируемое время с `date-for`, сегментами HH:mm[:ss] и старой семантикой 00:00 документировано, но не подтверждено как потребность всех оставшихся форм: в BeelineParams соответствующее Time read-only/disabled. Добавлять эти расширения только по установленному caller; регрессировать уже существующие потребители при изменении общих компонентов. Реальное midnight нельзя глобально подменять null.

`jquery.ui.mask.js` загружается V4 Page, но `.mask(...)` caller для этих 16 не подтверждён; `.editableSelect(...)` тоже не найден. Не подключай старые plugins и не разрешай свободный текст вместо строгого FK только из-за их наличия в репозитории. Если обнаружится реальный caller, добавь отдельную подтверждённую подзадачу raw/formatted/caret/IME/nullable поведения, не скрывай её под общим «маски готовы».

## 7. CL-06 — подтверждения, modal и три исхода

Источники: `v4_showConfirm`, `v4_confirmMsgBox`, `v4_dialog` в [V4](https://github.com/KescoDev/Styles/blob/fddc5a2157cf906402c50731e84cfa537abd7dba/js/Kesco.V4.js), [Confirm.js](https://github.com/KescoDev/Styles/blob/fddc5a2157cf906402c50731e84cfa537abd7dba/js/Kesco.Confirm.js), [текущий ConfirmDialog](https://github.com/Postnn/Clayzor.Lib.Web.Controls/blob/ea980be926ae975678314029ba5fc8aa68c675ba/Components/ConfirmDialog.razor). Нынешний общий ConfirmDialog возвращает boolean; LocationFact требует отличать Yes, No и Cancel. Добавь совместимый typed трёхисходный контракт поверх существующей dialog-основы, сохранив boolean consumers. Конкретное имя result-типа — решение Controls, не уже существующий класс.

Для каждого вызывающего сценария явно задаются: доступные кнопки, default focus, Escape/title close/backdrop semantics, начальное/возвращаемое поле фокуса, pending state и разрешённость закрытия. Не объявляй No универсальным синонимом Cancel. В legacy `v4_showConfirm` имеет отдельные callbacks, а `v4_confirmMsgBox` по умолчанию вызывает No при закрытии; это два разных контракта. Ожидание результата завершается не более одного раза. Dispose/caller cancellation завершает его как согласованную отмену жизненного цикла и не исполняет Yes/No/default бизнес-ветку. Подтверждённое пользовательское действие получает ровно один соответствующий callback.

Форма-диалог и message-dialog имели разные правила Escape. Не переноси общую блокировку всех Escape или старые числовые поправки размера окна. Modal focus trap, keyboard buttons, disabled pending, вложенное contact preview и возвращение к scanner должны работать совместно. Безопасное закрытие формы не означает автоматическое выполнение destructive/default команды.

В старом Confirm.js также есть номера/подписи документов, пересчёты и диалог звонка. Их наличие не требует встроить документный workflow или телефонию в каждую Inventory-форму. `CustomConfirmPhone` и status polling нужны только подтверждённой внешней интеграции и явному действию пользователя; hover контакта не делает звонок. Не переносить eval строковых callbacks/сырой HTML как контракт нового диалога.

Приёмка: все три кнопки LocationFact с разными результатами; Escape/крестик/backdrop согласно конкретному сценарию; двойной click; закрытие во время pending; textarea Enter; первый/default focus и return focus; повторный dialog; старый bool consumer. No/Cancel не очищают принятый lookup или незавершённый draft вопреки бизнес-правилу.

## 8. CL-07 — Grid: reuse, совместимость, несколько экземпляров

Сопоставь [Kesco.Grid](https://github.com/KescoDev/Styles/blob/fddc5a2157cf906402c50731e84cfa537abd7dba/js/Kesco.Grid.js), [Grid AGENTS](https://github.com/Postnn/Clayzor.Lib.Web.Controls/blob/ea980be926ae975678314029ba5fc8aa68c675ba/Components/Grid/AGENTS.md) и текущие ClayGrid partials/JS. Фильтры, сортировка, paging, группировка, видимость/порядок колонок, размеры, состояние, печать/Excel и ссылочные ячейки уже имеют современную реализацию. Переносить весь Grid.js или создавать новый грид не требуется. Для каждой формы сверяй доступные ей конкретные команды/колонки, а не наличие слова Grid в обоих проектах.

**Подтверждённое общее исправление:** [ClayDragState.DraggedColumn](https://github.com/Postnn/Clayzor.Lib.Web.Controls/blob/ea980be926ae975678314029ba5fc8aa68c675ba/Components/Grid/ClayDragState.cs) — process-static. Комментарий о Blazor circuit не делает static изолированным. Сделай drag source принадлежностью конкретного grid/drag-session с проверкой owner; другой grid/пользователь не подхватывает чужую колонку. Cleanup на drop/cancel/dispose; тест двух interleaved grids и двух circuits обязателен.

Каждому экземпляру нужны уникальные стабильные DOM/state IDs: default `clay-grid` не подходит нескольким таблицам одной страницы; JS ищет DOM и cleanupMap по ID. Префикс включает область формы/назначение таблицы; state не переходит от другой таблицы/пользователя/несовместимой версии schema. Восстановление state валидирует ещё существующие колонки и допустимые фильтры. Refresh дочерней карточки адресен и сохраняет context.

**Сохранить AGENTS: максимум один DynamicGrid на страницу.** NumPool с четырьмя коллекциями и Modifications с несколькими разделами строятся на подходящих статических ClayGrid/типизированных data sources; TypeEquipmentMenu — статический master и один DynamicGrid detail, если это соответствует metadata. Не исправлять ограничение «в обход» через несколько скрытых DynamicGrid или сброс глобальной регистрации refresh.

Текущий batch-selection хранит `HashSet<int>`, dynamic PK проходит `int.TryParse`. Строковые/составные ключи этих форм нельзя приводить к int или терять. Если задаче нужен одиночный выбор, достаточно typed row action/result формы; generic batch API расширять только при доказанном multi-сценарии и с отдельной миграцией consumers. Для NumPool стабильный row key учитывает вид связи/составной ключ, не позицию массива.

Legacy settings UI задаёт до пяти sort-приоритетов, legacy server/header ограничивает тремя, современный header — двумя; dialog/state проходят отдельным путём. Согласуй header/dialog/state, зафиксируй осознанное отличие и фактическую потребность metadata; не менять лимит всех гридов автоматически. В существующем value filter **all и none оба снимают этот фильтр**, что подтверждено старым server Grid и новым ClearedSentinel. Это действующий контракт UI Clayzor: сохрани его для существующих consumers. Более понятные дополнительные действия/режимы допустимы как совместимое расширение с явным подключением, проверками и сохранением прежних defaults; само описание другой семантики и зелёные тесты не разрешают ломать старое действие. Не смешивай этот фильтр с empty multiple return дерева. Cancel в dialog сохраняет прежний фильтр, снятие пользовательского фильтра не отменяет обязательный domain scope.

Styles выделяет полный текст ячейки двойным щелчком. Для сохранения этого UX предусмотри ограниченный общий hook/опцию текстовых ячеек, исключив action/link/edit controls; double-click не должен случайно выполнять edit/return или дублировать команду. Экспорт/печать используют согласованный набор данных/колонок/фильтров и формат времени CL-10; текст/HTML ячеек и ссылки формируются штатно, не исполняют callback code. Пустая выдача, error, loading и неполная/постраничная выдача различаются.

Приёмка затронутого сценария: sort/filter/page/group/column state, reload и испорченный state, два static grids на одной странице, строковый key, doubleclick versus action button без двойного открытия, child-save refresh, print/export с датой и локализованными значениями. Не повторяй весь тест-пакет без связи с изменением: общая регрессия проводится на интегрированном базисе по AGENTS.

## 9. CL-08 — Tree: multiple, поиск и доступный фокус

Источники: [TreeView JS](https://github.com/KescoDev/Styles/blob/fddc5a2157cf906402c50731e84cfa537abd7dba/js/Kesco.TreeView.js), [TreeView renderer](https://github.com/KescoDev/Kesco.App.Web.V4.Inventory/blob/12a6efae7eb310adec06a57f6d80b8d9e76985b4/Kesco.Lib.Web.Controls.V4/TreeView/TreeView.cs), [Tree AGENTS](https://github.com/Postnn/Clayzor.Lib.Web.Controls/blob/ea980be926ae975678314029ba5fc8aa68c675ba/Components/Tree/AGENTS.md), [current filter](https://github.com/Postnn/Clayzor.Lib.Web.Controls/blob/ea980be926ae975678314029ba5fc8aa68c675ba/Components/Tree/ClayTreeView.Filter.cs), [load result](https://github.com/Postnn/Clayzor.Lib.Web.Controls/blob/ea980be926ae975678314029ba5fc8aa68c675ba/Components/Tree/Models/ClayTreeLoadResult.cs) и полный [PROMPT_TerritorialEntity_search.md](PROMPT_TerritorialEntity_search.md). Развивай общий Tree/Select multiple API одним владельцем.

Не смешивай active/selected node и checked IDs. В legacy `three_state=false`, `whole_node=false`, `tie_selection=false`; checkbox не просто дублирует выделенную строку. При отметке узла снимаются checked ancestors/descendants **той же ветви**, соседние ветви остаются. Раскрытие/lazy-load и восстановление state не должны возвращать флажок, который пользователь уже снял. Начальные selectedids применяются один раз по явному состоянию; не повторно поверх действий пользователя.

Single return берёт подтверждённый выбранный узел; multiple Save — полный актуальный checked-набор, включая загруженные/незагруженные по договорённому ключевому состоянию. Disabled/недоступный/вне roots узел не превращается в разрешённый результат. Синтетический root=0 не является территорией: его нельзя вернуть, редактировать или удалить. Разрешённый empty Save очищает caller, Cancel сохраняет прежний массив (CL-01). Запрещено собирать результат обходом только видимых DOM-checkbox.

В текущем ClayTreeSelectionMode объявлены только None/Single, Multiple оставлен комментарием; готового multiple режима нет. Восстановление SelectedIds не равно DOM-focus. Добавь keyboard tree semantics: focusable node, arrows expand/collapse/next/previous, Home/End по согласованному видимому порядку, Space checkbox и Enter явное действие режима; не запускай общий Save формы случайно. Double-click текста раскрывает/сворачивает узел, быстрый набор ищет среди видимых узлов по согласованному правилу, не меняет поисковый фильтр и не перехватывает ввод в поле. После поиска, раскрытия, child edit, удаления или возврата focus попадает в существующий допустимый узел/поисковое поле. ARIA expanded/selected/checked отражает разные состояния. Дай общий node-tooltip formatter для ID и полного текста, если требуется legacy подсказка `#ID`, без частного DOM-патча страницы.

**Поиск:** нынешний filter при zero flatNodes вызывает LoadRootsAsync; возврат корней описан в текущем Tree AGENTS как часть TF_E. Это установленное поведение существующих consumers, а не автоматически доказанный дефект всех деревьев. Для новой TerritorySearch нужен отдельный empty-search state без подмены результата корнями. Добавь совместимый настраиваемый режим пустой выдачи в общий компонент и явно включи его в TerritorySearch; прежний default других деревьев сохрани, пока для конкретного потребителя не установлена самостоятельная необходимость изменения. Различай совпадения, ancestors как контекст, ограниченную выдачу и обычное browsing. Контракт count должен различать exact total, capped/HasMore и unknown: текущий max+1/truncate не доказывает полное число. Для Territory обязателен полный SQL total типа int до TOP100, отдельно от количества показанных узлов; optional total допустим для других деревьев. Error не становится empty. Текущий IClayTreeView не даёт готового публичного ApplyExternalFilter: добавь минимальный общий filter API/toolbar slot/композицию для быстрого ID/text поиска, содержит/начинается, используя одну существующую фильтровую модель и domain query.

Root scope/ancestor path/HTTP TerritoryData, filter/state persistence и бизнес-ключи остаются из частного промта. Хранение root-scoped state не должно открыть чужую ветку после изменения roots/прав; node text безопасен. Сохрани принятую современную single-path persistence; legacy collapse закрывал descendants, текущее in-memory поведение отличается — явно зафиксируй решение без возврата к сохранению всех ветвей. Territory действительно задаёт IsDraggable=true: подключи существующий общий DnD через domain adapter с guards/reparent/refresh из частного промта. Generic inline edit/add/delete остаются выключенными; полноценные карточки и их права не обходятся через F2 или скрытое tree action.

Приёмка: single/multiple/обычный режим; ancestor→child и child→ancestor checkbox, соседние ветви, снять до lazy load, collapse/reopen, duplicate selectedids, 0/1/100/101/32767/32768 совпадений и exact int total, пустой поиск versus пустой результат, stale async filter, synthetic root/roots restriction, keyboard/typeahead/double-click/restore focus, пустой Save versus Cancel, DnD и create/edit/delete child с адресным refresh.

## 10. CL-09 — интерактивный просмотр контактов

Реальная цепочка: [Page.RenderLinkPerson/RenderLink](https://github.com/KescoDev/Kesco.App.Web.V4.Inventory/blob/12a6efae7eb310adec06a57f6d80b8d9e76985b4/Kesco.Lib.Web.Controls.V4/Common/Page.cs) создаёт `v4_callerControl`, data-id/caller-type и `Config.contacts?cid=...&ctype=...&computerName=...`; [v4_setToolTip/v4_toolTipMouseEnter](https://github.com/KescoDev/Styles/blob/fddc5a2157cf906402c50731e84cfa537abd7dba/js/Kesco.V4.js) подключает [Kesco.qtip](https://github.com/KescoDev/Styles/blob/fddc5a2157cf906402c50731e84cfa537abd7dba/js/Kesco.qtip.js). Это AJAX-карточка с доступными внутри ссылками, а не обычный title. Подтверждены NumPool (клиенты/сотрудники), Maintenance, Modifications, Duty, LocationFact owner в dialog, а также автор настоящего Changed.

Современный [clayTooltipViewport](https://github.com/Postnn/Clayzor.Lib.Web.Controls/blob/ea980be926ae975678314029ba5fc8aa68c675ba/wwwroot/js/clayTooltipViewport.js) только корректирует viewport обычного MudTooltip; ClaySelect ItemTemplate/ViewItem не дают async contact card. Нужен единый типизированный preview/link слой с entity kind+ID+display и разрешёнными actions, общей загрузкой/error/retry/cancel и связью с CL-01. Имя API согласуется владельцем. [ClayChanged](https://github.com/Postnn/Clayzor.Lib.Web.Controls/blob/ea980be926ae975678314029ba5fc8aa68c675ba/Components/Form/ClayChanged.razor) подключается к нему минимально без изменения audit identity.

Сначала установи реальный contacts provider/DTO/доступность и права. Источник Styles раскрывает URL/поведение, но не полную схему данных внешнего приложения. Не выдумывай SQL-таблицы/права/поля контакта и не принимай произвольный remote HTML с исполнением scripts. Если подтверждённый provider пока доступен только как legacy card, отдельно опиши узкий совместимый способ отображения и trusted origin/содержимое, либо необходимый typed endpoint; обычный tooltip не выдавай за выполненный паритет.

Сохрани пользовательские возможности: отложенное открытие при hover (legacy 1000 ms), отмена ухода до показа, возможность перейти мышью в карточку (legacy hide delay 500), viewport/scroll, явная загрузка и ошибка, изоляция позднего ответа A→B. Значения задержек могут стать общими настройками с совместимым default. Должен быть keyboard/touch способ открыть/закрыть и пользоваться ссылками, focus не теряется в modal. Nested preview и фото/preference проверить по реальному contacts content; если они нужны, сохранить управляемое поведение ancestors, не DOM-копию qtip destroy/rebind.

View/read-only не разрешает изменение поля. В Select сохраняется AGENTS запрет ViewItem при ReadOnly/Disabled; доступный просмотр оформляется отдельно по правам. Hover/автозагрузка карточки не звонит, не сохраняет фото-preference и не выполняет бизнес-команду. Телефонные действия только явные, через подтверждённую интеграцию. `computerName` нельзя выдумать из UserAgent: при отсутствии desktop bridge определить поддерживаемый fallback.

Приёмка: контакты строки грида, audit author и owner внутри LocationFact dialog; быстрый hover A/B, уход/dispose до ответа, error/retry, keyboard/touch320–480px, внутренние ссылки через общий opener, readonly, отсутствие запросов/подписок после disposal. Проверка настоящего provider отделяется от component test с контролируемым loader.

## 11. CL-10 — единая семантика времени на экране, в печати и Excel

Legacy имеет `Kesco.toLocalTime`, `v4_toLocalTime`, `.localDT` и server `ToClientLocalTime`; часть строк уже преобразована. [ClayLocalTime](https://github.com/Postnn/Clayzor.Lib.Web.Controls/blob/ea980be926ae975678314029ba5fc8aa68c675ba/Components/Form/ClayLocalTime.razor) и [ClayChanged](https://github.com/Postnn/Clayzor.Lib.Web.Controls/blob/ea980be926ae975678314029ba5fc8aa68c675ba/Components/Form/ClayChanged.razor) уже вызывают [getOffsetMinutes](https://github.com/Postnn/Clayzor.Lib.Web.Controls/blob/ea980be926ae975678314029ba5fc8aa68c675ba/wwwroot/js/clayGridTimeZone.js) с UTC-датой записи. Переиспользуй это поведение; не создавай третий converter и не сдвигай уже локализованную строку второй раз.

Конкретное несовпадение: [InitClientOffset](https://github.com/Postnn/Clayzor.Lib.Web.Controls/blob/ea980be926ae975678314029ba5fc8aa68c675ba/Components/Grid/ClayGrid.Dynamic.cs) запрашивает offset текущего момента один раз; [ClayDateTimeConverter](https://github.com/Postnn/Clayzor.Lib.Web.Controls/blob/ea980be926ae975678314029ba5fc8aa68c675ba/Components/Grid/Dynamic/ClayDateTimeConverter.cs) применяет сдвиг только к Kind.Utc и для DateTimeOffset берёт `.DateTime`; [DynamicSql](https://github.com/Postnn/Clayzor.Lib.Entities/blob/bf909e66d89a9a9c2f3fdc5069dd03b9b56368d7/DynamicGrid/DynamicSql.cs) отдаёт Dapper values без нормализации Kind. [Startup](https://github.com/Postnn/Kesco.App.Web.Inventory/blob/b3da274962c3c0811f71fbfe196f188ed3b5f659/Program.cs) вызывает DapperColumnMapper, но [его реализация](https://github.com/Postnn/Clayzor.Lib.Entities/blob/bf909e66d89a9a9c2f3fdc5069dd03b9b56368d7/MedicalTests/MedicalTest.cs) регистрирует только column/property mapping, не UTC type handler; [DAL](https://github.com/Postnn/Clayzor.Lib.DALC/blob/4491634cb87272b24ac5b3e90e9fc43e1648963d/DbManager.cs) также не исправляет этот контракт. Вывод относится к поданному Unspecified/offset и сезонным датам, а не к якобы наблюдавшейся конкретной live SQL строке.

Для metadata типов 10/13 и подтверждённых audit-колонок явно зафиксируй UTC instant: SQL DateTime Kind.Unspecified трактуется по column contract; DateTimeOffset сохраняет instant; строки разбираются только по подтверждённому формату/семантике. Другие бизнес-даты не помечаются UTC автоматически. Offset берётся для даты записи/выбранной зоны, а не текущего времени; реализуй эффективное пакетирование/кэш без JS roundtrip каждой ячейки при каждом render.

[Экран/печать/Excel](https://github.com/Postnn/Clayzor.Lib.Web.Controls/blob/ea980be926ae975678314029ba5fc8aa68c675ba/Components/Grid/Dynamic/ClayDynamicCellReader.cs) должны пользоваться согласованным conversion contract. Не теряй offset при промежуточной сериализации. Определи отображение до JS-ready/при его ошибке; текущие LocalTime и Changed имеют разные fallback, нельзя показывать необозначенный UTC как окончательное local. Изменение параметров/значения после render обновляет display, без двойного сдвига.

Отдельно: Beeline.TimeZone — бизнес-справочник с Windows key; Duty date/DateOff и период Modifications — date-only; локализованный tooltip NumPool мог быть уже преобразован сервером. Эти три случая не заменяются browser timezone по общему правилу.

Приёмка: UTC/SQL Unspecified/DateTimeOffset одного instant; UTC+3, отрицательный, +05:30/+05:45; переход суток/месяца/года; зимняя и летняя дата в DST-зоне; NULL/ошибочная строка; повторный render/изменение значения; одинаковые экран/tooltip/print/export. Date-only round-trip остаётся прежней календарной датой.

## 12. CL-11 — присутствие редакторов по FORM-09

Историческая справка о legacy. [Kesco.SignalR](https://github.com/KescoDev/Styles/blob/fddc5a2157cf906402c50731e84cfa537abd7dba/js/Kesco.SignalR.js) регистрирует id страницы, entity/item, editable/changed и пользователя, после reconnect регистрируется снова, строит список других активных пользователей. [EntityPage.EntitySyncModifiedData](https://github.com/KescoDev/Kesco.App.Web.V4.Inventory/blob/12a6efae7eb310adec06a57f6d80b8d9e76985b4/Kesco.Lib.Web.Controls.V4/Common/EntityPage.cs) может переиспользовать изменённый Entity/OriginalEntity другой страницы; [TranslateCtrlEvent/RefreshPage](https://github.com/KescoDev/Kesco.App.Web.V4.Inventory/blob/12a6efae7eb310adec06a57f6d80b8d9e76985b4/Kesco.Lib.Web.Controls.V4/Common/Page.cs) пересылает изменения контролов и RefreshForce страницам того же объекта; [KescoHub](https://github.com/KescoDev/Kesco.App.Web.V4.Inventory/blob/12a6efae7eb310adec06a57f6d80b8d9e76985b4/Kesco.Lib.Web.SignalR/KescoHub.cs) и [handler](https://github.com/KescoDev/Kesco.App.Web.V4.Inventory/blob/12a6efae7eb310adec06a57f6d80b8d9e76985b4/Kesco.Lib.Web.Controls.V4/Handlers/SignalRHubHandler.cs) связывают страницы. Это предметная логика поверх транспорта. Blazor Server SignalR сам по себе её не реализует.

Для каждого редактора существующей сущности проверь подключение общей панели. Сопоставь тип, полный ключ, область данных и режим доступа. Пустой обработчик SignalR или `IsCollaborateWork=false` в legacy не отменяет FORM-09. У новой карточки дождись подтверждённого ключа. Не объединяй новые записи в группу 0.

Идентичность участника и доступ к сущности проверяй на сервере при каждом опросе. Идентификатор сотрудника не входит в общий ключ сущности. При смене записи и пользователя отбрасывай старые ответы. Отзыв прав прекращает выдачу списка коллег.

Показывай других редакторов с объединением вкладок одного сотрудника. При потере связи обозначь неизвестное состояние. Сохрани ввод и доступность разрешённых команд. Присутствие не подменяет проверки конфликтов при записи.

Не переноси `TranslateCtrlEvent`, `RefreshForce`, передачу полей, черновиков и общие изменяемые объекты между сеансами. Адресное обновление своего родителя после успешной записи остаётся отдельным действием.

Используй действующий реестр процесса, отдельные аренды, продление и истечение срока. При восстановлении связи повторно проверь доступ. Не заявляй видимость в другом процессе или приложении без отдельной проверки. Изменения инфраструктуры и БД в это задание не входят.

Проверь двух сотрудников на одной записи, повторные вкладки, просмотр, различие типов и составных ключей, смену записи, позднее освобождение старой аренды, отзыв прав и повторное подключение. Укажи фактическую область видимости и отсутствие передачи значений.

## 13. CL-12 — lifecycle, state, внешние границы и ресурсы

Не включай Styles целиком. В [ready/removeLocationStorage](https://github.com/KescoDev/Styles/blob/fddc5a2157cf906402c50731e84cfa537abd7dba/js/Kesco.js) находится `window.localStorage.clear()`: это уничтожит настройки окон/гридов/дерева всего origin. Любая миграция/очистка затрагивает только собственные версионированные ключи. Не копировать ambient global event, синхронный XHR, общий mutable XHR для async, XML+eval patching, произвольный HTML/callback, document.domain/ActiveX/showModalDialog/Silverlight. Их замена — штатные typed callbacks/Blazor rendering и минимальный JS interop по необходимости.

Каждый изменяемый JS helper имеет instance owner, bounded pending work, корректные bind/unbind и disposal после rerender/навигации/circuit loss. Проверять timers, RAF, listeners, observers, subscriptions, ObjectReference и stale callbacks. Повторное открытие формы не удваивает handlers. Static mutable user/drag/selection state недопустим; неизменяемые общие настройки допустимы. Storage/cookies не являются глобальной шиной результатов новых форм.

ClayNavigationMenu уже содержит hover 300, click/touch, arrows/Home/End/Escape/Tab, viewport, disabled и disposal; [component](https://github.com/Postnn/Clayzor.Lib.Web.Controls/blob/ea980be926ae975678314029ba5fc8aa68c675ba/Components/Navigation/ClayNavigationMenu.razor.cs) и [JS](https://github.com/Postnn/Clayzor.Lib.Web.Controls/blob/ea980be926ae975678314029ba5fc8aa68c675ba/wwwroot/js/clayNavigationMenu.js) переиспользуются. Проверить лишь подключение/затронутую регрессию; второй Menu.js не создавать. Обычные tooltips не теряют экранирование, keyboard/touch доступ и viewport. Формы320–480px не прячут единственную команду за недоступным overflow.

DocPage/signatures/DocView, ConfirmPhone/ContactRedirector, V3 SOAP/MD5 helpers и desktop clientName имеют отдельные внешние контракты. Все 16 форм — Page/EntityPage, не DocPage; найденная EquipmentForm-ссылка документа относится к действующему агенту и существующему внешнему процессу. Зафиксируй внешние зависимости/совместимость отдельно, не расширяй незаметно объём пакета. Runtime/vendor-файлы из AUDIT — карта происхождения поведения, не список NPM-пакетов для установки. Новый проект использует свои штатные ресурсы `_content`, не Windows/IIS case-insensitive пути Styles.

## 14. Порядок исполнения и работа нескольких агентов

1. Оркестратор пересверяет HEAD/AGENTS/существующие исправления и публикует маленькие API-контракты: результаты/отмена, focus/commit, draft/reconnect, Tree multiple, date/UTC, contact provider, collaboration eligibility.
2. Независимо идут ветви: окна+dialogs (CL-01/06), form lifecycle+inputs (CL-02/03/04/05), Grid/Tree/time (CL-07/08/10), contacts/collaboration (CL-09/11) по доступным слотам. Это роли, не требование держать четыре дополнительных агента. Пересечения `Form`, Select, Grid и DI резервируются по конкретным файлам; CL-12 проверяет каждый владелец на своём изменении.
3. Не жди всех CL для старта каждой формы. Read model/UI готовятся по согласованному контракту; интеграция ждёт только своих обязательных CL. Finder single не ждёт Tree multiple; TypeEquipmentMenu не ждёт contacts; Ping не ждёт collaboration. Форму нельзя принять с неработающей нужной ей функцией под ссылкой «будет общая библиотека».
4. Один интегратор последовательно принимает shared API/реализацию, затем consumers, затем caller/menu/metadata и совместные проверки. После изменения common contract зависимые агенты получают версию и миграционную delta; не создают свой shim для прежней версии.
5. Роли и версии фиксируются в handoff оркестратора. Реальный max1 DynamicGrid, Select readonly policy и текущие EquipmentForm/Net reservations остаются ограничениями параллельного плана.

Если contact backend или multiuser стенд недоступны, зафиксируй точную блокировку соответствующего CL/consumer и продолжай остальные; нельзя объявить отсутствующую карточку обычным title или collaboration одним SignalR connect. Согласование владельцев/контрактов внутри задачи не требует повторного разрешения пользователя.

## 15. Минимальная матрица проверки общего изменения

| Проверка | Наблюдаемый результат | Связанные CL |
|---|---|---|
| Два selectors и разные ключи | Каждый caller получает только свой результат один раз | 01/04/12 |
| Empty multi Save / Cancel | Первый очищает набор, второй сохраняет исходный | 01/08 |
| Старая boolean JSInterop точка | Продолжает корректно открывать карточку после нового bridge | 01 |
| Последний ввод + немедленный Save | Валидация/запись видит полный текст, один вызов | 02/03/05 |
| Advanced/Create без мыши | Действия доступны и не исчезают от внутреннего blur | 04 |
| Invalid dirty + уход/reconnect | Draft не теряется; unknown write не повторяется | 02 |
| Серия сканов LocationFact | Каждое подтверждение соответствует своему оборудованию; focus актуален | 03/06 |
| Yes/No/Cancel | Три разные ветви формы, callback однократен | 06 |
| Два grids/circuits в drag | Ни колонка, ни state другого экземпляра не затронуты | 07/12 |
| Поиск дерева 0/100/101+ | Empty отдельно от roots; total/HasMore честны | 08 |
| Checkbox parent/child/lazy | Соседние ветви сохранены, снятые не восстанавливаются | 08 |
| Contact hover→уход→другой ID | Нет чужой/поздней карточки или побочного бизнес-действия | 09 |
| UTC instant в трёх CLR представлениях | Одинаковое local display/print/export по дате записи | 10 |
| Календарная дата в разных зонах | День/ключ/период неизменны | 05/10 |
| Два пользователя clean/dirty | Видны другие редакторы. Поля изолированы, конфликт сохраняет локальный ввод | 02/11 |
| Network loss, IIS restart, F5/full reload | Живой редактор при reconnect сохраняет raw/children/baseline. Полный reload начинает с БД. Восстановление не повторяет команду | 02 / G0.6 |
| Dispose/remount/закрытие | Технический Dispose сохраняет живой контекст. Штатное закрытие удаляет записи и указатель экземпляра, включая защиту от позднего autosave | 12 и затронутые CL |

Чистые функции/parser/serializer можно проверять unit-тестом; порядок browser blur/focus/window/keyboard и реальные JS lifetime — браузером; права/источники/concurrency — интеграционно на разрешённом стенде. Не пиши тесты, повторяющие только текущую реализацию без проверки требования. Выполни предусмотренные AGENTS build/test gates на интегрированных версиях и перечисли фактически проверенное отдельно от непроверенного.

## 16. Что сдать

Передай изменения общих библиотек и минимальных consumers; матрицу CL→реальные символы/файлы/потребители; совместимость публичных API и intentional differences; source→implementation по AUDIT; результаты проверок с условиями окружения; текущие SHA/patch и handoff. Для каждого CL явно: не требуется подтверждённым consumers / уже реализовано и проверено / изменено и проверено / конкретно блокировано. Заявление «Styles перенесён» без этой карты не является приёмкой.

Для CL-02 зафиксируй результаты §3.7, включая живой reconnect, выдачу RAM-ключа, миграцию, адресное удаление, сохранение N+1 и защиту от повторного выполнения после закрытия и перезапуска. Исправленный guard закрывает только часть G0.6.

Готовность shared-подзадачи не равна готовности всех 16 форм; существование бизнес-формы не равно проверке её нужных CL. Заверши полный применимый пользовательский сценарий и отрази оставшиеся внешние ограничения точно, не маскируя их общим статусом.

Для каждой изменённой CL-задачи сдай краткую таблицу «проблема legacy/current → решение Clayzor → сохранённый бизнес-сценарий → проверка». Покажи, как устранён конкретный дефект или обеспечена отсутствовавшая возможность, чем подтверждены отсутствие потери данных/повторной команды/чужого состояния и совместимость нужных consumers. Дополнительно приложи карту затронутых существующих consumers, contract/default и результаты до/после на интегрированном базисе. Существующий корректный компонент переиспользуется без искусственного переписывания. Приёмка требует функциональной полноты, качества и отсутствия внесённых регрессий; «работает как legacy» не оправдывает известную ошибку, а «сделано современно» не оправдывает потерянный бизнес-сценарий или сломанный прежний consumer.
