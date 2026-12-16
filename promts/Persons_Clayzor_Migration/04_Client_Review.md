# Клиентская логика и общие сборки · ревизия 2

Работай по [оркестратору](00_Persons_Clayzor_Orchestrator.md). Ниже собраны изменения 37 заданий. Критерий C входит в сам промт и Checks.csv. Новые самостоятельные шаги — [P42](tasks/P42.md) для проверки подключений, [P43](tasks/P43.md) для общих полей выбора, [P44](tasks/P44.md) для действий из контактов и [P45](tasks/P45.md) для сохранения истории замещений.

## Что удалось воспроизвести без приложения

[Сценарий Node.js](evidence/replay.cjs) проверяет идентификаторы четырёх Git-объектов и выполняет отдельные фрагменты кода исходной ревизии с подменёнными зависимостями. Запуск из корня пакета с Node.js 18 или новее. Передай корень локальной копии репозитория Persons на 20eb6b4.

```sh
node evidence/replay.cjs /path/to/Kesco.App.Web.Mvc.Persons
```

[Вывод выполненного запуска](evidence/replay.txt). Все десять проверок сравнивают наблюдение со старым поведением. Строки с дефектами должны давать другой результат в целевом продукте. Пробы не запускают HTML-страницу, SQL, сетевые вызовы и полный цикл Knockout.

| Проба | Наблюдение | Проверка Clayzor |
|---|---|---|
| JS01, JS02 | Сумма 1, 2, 4 даёт 7. Повтор 1, 1 даёт 2 | Один и тот же бит не меняет смысл фильтра. Включение повтора в реальном интерфейсе не доказано |
| JS03–05 | Для RU есть полная форма и инициалы. Для Lat дополнительно Anna I. Одно отчество не создаёт вариант | Сверить набор по языкам и требование имени либо фамилии. Не подменять ручной ввод |
| JS06 | После чтения S7 ключ S7 остался, удалялся 7 | Одноразовое использование и сброс старой версии. Появление ошибки на экране зависит от последующих вызовов |
| JS07 | Незавершённый запрос → refresh 7 → закрытие | На имитаторе отложить ответ. До успеха нет чтения и отметки о результате |
| JS08–10 | При дне 15 января дата 15 января выглядит верно. При дне 31 января она стала 15 февраля. 31 февраля превратилось в 3 марта | Фиксированная дата не зависит от сегодняшнего дня. Невозможную дату отклонить. Проверка касается отображения, фактическое значение в SQL требует отдельной сверки |

## Кто отвечает за действие

| Цепочка | Когда допустим эффект |
|---|---|
| Общий Dispatch → обработчик → результат | Только когда определены конкретная команда, права и состояние. Статус транспорта сам по себе не подтверждает бизнес-результат |
| Поиск → новая карточка → окно выбора | Завершение выбора один раз после подтверждённого результата. Отмена сохраняет фильтры |
| Досье → карточка → sectionId | Инвалидировать только зависимые данные текущего владельца. Отдельно обновить сводку и права, если они изменились |
| ЮЛ → локальные реквизиты → ЮЛ | До сохранения нового лица меняется только состояние родительской формы |
| Адрес или номер → пересчёт → сохранение | Версия результата совпадает с версией ввода и лицом. Просмотр и нормализация не запускают вызов |
| Users → место или замещение | Владелец операции проверяет право и подтверждение. Различать добавление, перенос, окончание периода и удаление строки |
| Сбой после отправки записи | Следовать DR-01. Не выдавать отказ или неизвестность за успех. Не запускать автоматический повтор и контрольное чтение с неясным исходом |

## Дополнения к существующим заданиям

### [P01](tasks/P01.md) · Границы миграции и эталонные данные

Архив содержит копию STYLES. Общий Kesco.js регистрируется через другой URL. Серверный AppCommon генерируется отдельно.

**Проверить.** Сохрани в исходном протоколе версии страниц и контрольные суммы реально загруженных скриптов, если есть доступ. Сопоставь результаты с P42. Не включай в протокол содержимое cookies или ответы с персональными данными.

**P01-C** · Если набор скриптов на стенде отличается от репозитория, отдельно указаны затронутые задания. Нет приписанных стенду результатов.

[Legacy · Kesco.Web.Mvc.SharedViews/Views/Shared/PageHeadSection.cshtml L153](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Web.Mvc.SharedViews/Views/Shared/PageHeadSection.cshtml#L153) · [Legacy · Kesco.Web.Mvc.UI/UI/WebViewPageT.cs L51](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Web.Mvc.UI/UI/WebViewPageT.cs#L51)

### [P03](tasks/P03.md) · Подключения, метаданные и контракты SQL

Настройки пишутся INSERT через представление, актуальность содержит 0 вместо явного автора, завершение замещений использует календарную дату сервера.

**Проверить.** Проверь, кто вычисляет автора и заменяет существующий параметр. Сверь метаданные представления, механизмы БД, день сервера и UTC. Не меняй схему для воспроизведения предположений.

**P03-C** · Для каждой из трёх операций известны владелец, ключ, момент времени, ожидаемая кратность и эффект повтора либо явно отмечен блокер.

[Legacy · Kesco.ApplicationServices/DataAccess/Accessor.cs L168](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.ApplicationServices/DataAccess/Accessor.cs#L168) · [Legacy · Kesco.Employees.BusinessLogic/DataAccess/EmployeeAccessor.cs L301](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Employees.BusinessLogic/DataAccess/EmployeeAccessor.cs#L301) · [Kesco.Persons.BusinessLogic/DataAccess · ContactActualAccessor.cs L18](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.BusinessLogic/DataAccess/ContactActualAccessor.cs#L18)

### [P04](tasks/P04.md) · Права на лицо, раздел и операцию

Видимость досье, право на рабочее место и доступ к форме сотрудника проверяются разными путями. Уровень в клиенте меняется асинхронно.

**Исправить.** Проверяй действующего сотрудника и конкретную команду при исполнении, включая ввод по ID, печать и подсказки. При смене владельца исключи использование прежнего разрешения до получения нового.

**P04-C** · Если отозвать право после открытия или заменить владельца до ответа, старая модель не позволяет сохранить и не раскрывает закрытые данные.

[Kesco.Persons.Web/Models · Dossier/DossierViewModel.cs L541](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Web/Models/Dossier/DossierViewModel.cs#L541) · [Kesco.Persons.Web/Models · Dossier/DossierViewModel.cs L579](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Web/Models/Dossier/DossierViewModel.cs#L579) · [Kesco.Persons.Web/Controllers · ContactController.cs L82](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Web/Controllers/ContactController.cs#L82) · [Legacy · Kesco.Employees.BusinessLogic/DataAccess/EmployeeAccessor.cs L163](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Employees.BusinessLogic/DataAccess/EmployeeAccessor.cs#L163)

### [P05](tasks/P05.md) · Общие окна, маршруты и результат выбора

POST открывает Start и переносит clientContext. В kesco.dialog.js функции getContext и closeDialogEx ищут объект окна в реестре. Общая страница ответа при наличии sectionId у первого объекта вызывает refreshSection, иначе передаёт результат окну.

**Сохранить.** Определи тип операции до запуска. Раздели выбор, изменение раздела, локальное редактирование и отмену. Внутренний результат Clayzor привяжи к окну, лицу, запросу и разрешённой секции. Старую сериализацию вынеси на подтверждённую внешнюю границу, без общего RetVal и зависимости от Referrer.

**P05-C** · Пустой массив, отмена, отсутствующий родитель и просроченный ответ не вызывают ни записи, ни перехода. После подтверждённого изменения обновляется нужная секция ровно один раз, второй callback выбора не возникает.

[Kesco.Persons.Web · STYLES/Scripts/kesco.dialog.js L57](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Web/STYLES/Scripts/kesco.dialog.js#L57) · [Kesco.Persons.Web · STYLES/Scripts/kesco.dialog.js L79](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Web/STYLES/Scripts/kesco.dialog.js#L79) · [Legacy · Kesco.Web.Mvc.SharedViews/Views/Shared/Start.cshtml L24](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Web.Mvc.SharedViews/Views/Shared/Start.cshtml#L24) · [Legacy · Kesco.Web.Mvc.UI/Infrastructure/ClientContextRequestFilterAttribute.cs](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Web.Mvc.UI/Infrastructure/ClientContextRequestFilterAttribute.cs) · [Legacy · Kesco.Web.Mvc.SharedViews/Views/Shared/DialogResultForm.cshtml L4](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Web.Mvc.SharedViews/Views/Shared/DialogResultForm.cshtml#L4) · [Legacy · Kesco.Web.Mvc.SharedViews/Views/Shared/DialogResult.cshtml L43](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Web.Mvc.SharedViews/Views/Shared/DialogResult.cshtml#L43) · [Kesco.Persons.Web/Controllers · NaturalController.cs L403](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Web/Controllers/NaturalController.cs#L403) · [Kesco.Persons.Web/Controllers · JuridicalController.cs L319](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Web/Controllers/JuridicalController.cs#L319)

### [P06](tasks/P06.md) · Настройки, язык и состояние редакторов

prepareParams и асинхронный saveSettings связаны с выгрузкой. Часть сохранения зависит от редактируемости чужого фильтра PersonWhereSearch. Сервер записывает пары в цикле.

**Исправить.** Сохраняй только изменённые разрешённые предпочтения. Исключи внешние ограничения и значения по умолчанию из чужого контекста. Учитывай подтверждение записи независимо от закрытия браузера. Ошибку настройки отдели от результата бизнес-команды.

**P06-C** · В двух окнах одного CLID меняют разные параметры. Сохранились оба, недоступная область поиска не мешает размеру страницы. Закрытие формы не откатывает успешную команду.

[Kesco.Persons.Web/Views · Search/Index.cshtml L120](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Web/Views/Search/Index.cshtml#L120) · [Kesco.Persons.Web/Views · Search/Index.cshtml L1083](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Web/Views/Search/Index.cshtml#L1083) · [Legacy · Kesco.Web.Mvc.SharedViews/Views/Shared/_Layout.cshtml](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Web.Mvc.SharedViews/Views/Shared/_Layout.cshtml) · [Legacy · Kesco.Web.Mvc.SharedViews/Views/Script/AppCommon.cshtml L1051](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Web.Mvc.SharedViews/Views/Script/AppCommon.cshtml#L1051) · [Legacy · Kesco.Web.Mvc.UI/Infrastructure/ControllerEx.cs L230](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Web.Mvc.UI/Infrastructure/ControllerEx.cs#L230) · [Legacy · Kesco.ApplicationServices/DataAccess/Accessor.cs L168](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.ApplicationServices/DataAccess/Accessor.cs#L168)

### [P07](tasks/P07.md) · Поиск, ограничения вызова и маски фильтров

Суммирование флагов при повторе 1 даёт 2. Сборка даты из текущего дня и месяца может сдвинуть её. Нулевые и отрицательные тики не проходят условие >0.

**Исправить.** Проверь разрешённые биты каждого поля, убери повторы до объединения, неизвестное значение не расширяет выдачу. Различай отсутствие, пустую строку, строку 0 и _имя при отсутствии явного default. Дату разбирай строго в заявленных форматах. Не отбрасывай молча ошибку или ограничение до 1970.

**P07-C** · JS01–02 и JS08–10. Повтор флага 1 остаётся 1, январь остаётся январём, 31 февраля отклонено до поиска. Для 01.01.1970 и более ранней даты есть явное решение по договору.

[Legacy · Kesco.Web.Mvc.UI/Filtering/QSFilterSetting.cs L18](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Web.Mvc.UI/Filtering/QSFilterSetting.cs#L18) · [Legacy · Kesco.Web.Mvc.UI/Filtering/FilterSetting.cs](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Web.Mvc.UI/Filtering/FilterSetting.cs) · [Legacy · Kesco.Web.Mvc.UI/Filtering/ArrayQSFilterSetting.cs](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Web.Mvc.UI/Filtering/ArrayQSFilterSetting.cs) · [Kesco.Persons.Web/Views · Search/Index.cshtml L84](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Web/Views/Search/Index.cshtml#L84) · [Kesco.Persons.Web/Views · Search/Index.cshtml L357](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Web/Views/Search/Index.cshtml#L357) · [Kesco.Persons.Web/Models · Search/SearchViewModel.cs L255](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Web/Models/Search/SearchViewModel.cs#L255) · [Kesco.Persons.Web/Controllers · SearchController.cs L54](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Web/Controllers/SearchController.cs#L54)

### [P08](tasks/P08.md) · Форма поиска и возврат из таблицы

Сброс меняет только доступные настройки. В строке различаются просмотр, интерактивная подпись и возврат. При создании передаётся text.

**Сохранить.** Восстанови сброс редактируемых области и способа на 1, текста на пусто, отключение доступных дополнительных фильтров. Сохрани навязанные условия. Раздели команды просмотра, выбора и создания. Повтори проверку после подключения P24 и P26.

**P08-C** · Клик возврата не открывает досье, обычный просмотр не завершает выбор. При отмене создания или пустом результате исходный поиск и позиция сохранены.

[Kesco.Persons.Web/Views · Search/Index.cshtml L332](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Web/Views/Search/Index.cshtml#L332) · [Kesco.Persons.Web/Views · Search/Index.cshtml L459](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Web/Views/Search/Index.cshtml#L459) · [Kesco.Persons.Web/Views · Search/Index.cshtml L945](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Web/Views/Search/Index.cshtml#L945) · [Kesco.Persons.Web/Views · Search/Index.cshtml L976](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Web/Views/Search/Index.cshtml#L976)

### [P09](tasks/P09.md) · Выбор лица и краткая информация

У полного выбора принудительно область 1 и лимит 9. Ссылка расширения несёт CLID и текст. Восстановление по ID идёт отдельно от поиска.

**Исправить.** Сохрани исходные ограничения при смене способа выбора, включая проверку окончательного результата. Для подсказки разграничь URI_person_info и URI_user_info. Изолируй ответы по владельцу, ID и поколению.

**P09-C** · Недопустимый для выбора ID нельзя принять через расширенное окно или прямое подставление. Подсказка закрытой строки не появляется у следующей.

[Kesco.Persons.Controls · Controllers/PersonSelectController.cs L50](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Controls/Controllers/PersonSelectController.cs#L50) · [Kesco.Persons.Controls · Controllers/PersonSimpleSelectController.cs L42](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Controls/Controllers/PersonSimpleSelectController.cs#L42) · [Legacy · Kesco.Web.Mvc.UI.Controls/Infrastructure/KescoSelectBaseController.cs L48](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Web.Mvc.UI.Controls/Infrastructure/KescoSelectBaseController.cs#L48) · [Legacy · Kesco.Web.Mvc.UI.Controls/Infrastructure/KescoSelectBaseController.cs L246](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Web.Mvc.UI.Controls/Infrastructure/KescoSelectBaseController.cs#L246) · [Kesco.Persons.Web · STYLES/Scripts/kesco.controls.js L21](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Web/STYLES/Scripts/kesco.controls.js#L21)

### [P10](tasks/P10.md) · Справочники проекта, территории, сотрудника и ОПФ

Проект использует отдельные признаки подчинённых и всех проектов. Передача даже строкового 0 вызывает блокировку переключателей в браузере.

**Сохранить.** Сверь CLID=20 и Limit=9 именно для поля поиска проекта. Не переноси общую нормализацию ошибочного целого в 0 в ограничения доступа. Раздели заданное значение, блокировку и применение.

**P10-C** · При PersonAllBProject=0, 1, отсутствии параметра и недопустимом тексте проверены доступность, значение в запросе и восстановление после сброса.

[Kesco.Persons.Web/Models · Search/Filtering/BusinessProjectFilterSetting.cs](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Web/Models/Search/Filtering/BusinessProjectFilterSetting.cs) · [Kesco.Persons.Web/Views · Search/Index.cshtml L246](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Web/Views/Search/Index.cshtml#L246) · [Legacy · Kesco.Web.Mvc.UI/Filtering/BooleanQSFilterSetting.cs](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Web.Mvc.UI/Filtering/BooleanQSFilterSetting.cs) · [Legacy · Kesco.Web.Mvc.UI/Filtering/IntQSFilterSetting.cs](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Web.Mvc.UI/Filtering/IntQSFilterSetting.cs)

### [P12](tasks/P12.md) · Секции досье, история и обновление

Предзагрузка берётся по S+ID и удаляется по ID. В старом серверном кэше 100 секунд. Режимы истории 0, 1 и 2 взаимно исключаются.

**Исправить.** Потребляй предзагрузку один раз. При сохранении, смене лица, прав или истории инвалидируй затронутый результат. Не смешивай свернуто, пусто, недоступно и сбой. При ошибке одной секции сохрани доступность остальных.

**P12-C** · JS06. После обновления и повторного раскрытия старая версия не возвращается. При смене 1→2→0 запоздалый результат 1 игнорируется, нет повторных обработчиков.

[Kesco.Persons.Web/Views · Dossier/Index.cshtml L321](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Web/Views/Dossier/Index.cshtml#L321) · [Kesco.Persons.Web/Views · Dossier/Index.cshtml L379](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Web/Views/Dossier/Index.cshtml#L379) · [Kesco.Persons.Web/Views · Dossier/Menu.cshtml L180](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Web/Views/Dossier/Menu.cshtml#L180) · [Kesco.Persons.Web/Models · Dossier/DossierViewModel.cs L441](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Web/Models/Dossier/DossierViewModel.cs#L441)

### [P13](tasks/P13.md) · Меню, команды и ссылки разделов

resourceRef открывает URI_resource_form по data-id. Справка берёт HelpTopic или hlpIndex.

**Сохранить.** Проверь адреса Resources и URI_wiki_help на текущем окружении, область ID и привязку клавиши F1 к верхнему окну. Подключи штатную навигацию и справку Clayzor.

**P13-C** · Клик ресурса из обновлённой секции открывает один ресурс с его ID, F1 во вложенной форме использует её тему. Недоступный адрес не объявлен успешным.

[Kesco.Persons.Web/Views · Dossier/Index.cshtml L570](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Web/Views/Dossier/Index.cshtml#L570) · [Legacy · Kesco.Web.Mvc.SharedViews/Views/Script/AppCommon.cshtml L84](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Web.Mvc.SharedViews/Views/Script/AppCommon.cshtml#L84) · [Legacy · Kesco.Web.Mvc.SharedViews/Views/Script/AppCommon.cshtml L1128](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Web.Mvc.SharedViews/Views/Script/AppCommon.cshtml#L1128)

### [P18](tasks/P18.md) · Печать, документы и вызовы из досье

Поиск документов по лицу и открытие конкретного документа имеют разные аргументы. У старого моста есть промежуточный WAIT и отдельные error и value.

**Исправить.** Уточни значение 0. Не выдавай отсутствие сообщения за найденный документ. Изолируй ожидание, ограничь его временем, исключи вторую отправку и потерю корреляции при закрытии. Используй имитатор для проверки.

**P18-C** · WAIT → результат, WAIT → таймаут, ошибка транспорта, значение -1, 0 и два окна различаются. После таймаута повторной команды нет.

[Kesco.Persons.Web/Views · Dossier/Menu.cshtml L98](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Web/Views/Dossier/Menu.cshtml#L98) · [Kesco.Persons.Web/Views · Dossier/Menu.cshtml L211](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Web/Views/Dossier/Menu.cshtml#L211) · [Kesco.Persons.Web · STYLES/Scripts/kesco.srv4js.js L143](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Web/STYLES/Scripts/kesco.srv4js.js#L143) · [Legacy · Kesco.Web.Mvc.SharedViews/Views/Script/AppCommon.cshtml L88](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Web.Mvc.SharedViews/Views/Script/AppCommon.cshtml#L88)

### [P19](tasks/P19.md) · Темы, каталоги и разрешённые типы

Шаблон хранит строку ID, объединяет замену и исключения, при изменении перерисовывает список и возвращает фокус. Часть состояния берётся из DOM.

**Исправить.** Модель выбранных ID едина. Вычисляй разрешённую замену по наборам, не по DOM. Повторная тема не дублирует тип. Запоздалый список не возвращает удалённое. Отмена уточнения сохраняет состав и фокус.

**P19-C** · Две быстрые смены темы и пересекающиеся списки исключений. Сохранились соседние темы, нет повторного ID и возврата устаревшей подписи.

[Kesco.Persons.Web/Views · Shared/EditorTemplates/PersonTypesList.cshtml L34](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Web/Views/Shared/EditorTemplates/PersonTypesList.cshtml#L34) · [Kesco.Persons.Web/Views · Shared/EditorTemplates/PersonTypesList.cshtml L75](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Web/Views/Shared/EditorTemplates/PersonTypesList.cshtml#L75) · [Kesco.Persons.Controls · Views/Shared/EditorTemplates/PersonThemeSelect.cshtml](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Controls/Views/Shared/EditorTemplates/PersonThemeSelect.cshtml) · [Kesco.Persons.Controls · Controllers/PersonThemeSelectController.cs L229](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Controls/Controllers/PersonThemeSelectController.cs#L229)

### [P20](tasks/P20.md) · Запись типов лица и обновление досье

choosetypes ведёт к EditTypes, затем к проверке и записи. В досье пустой набор вызывает возврат к выбору.

**Сохранить.** Перед записью сформируй итоговый набор с неизменяемыми назначениями и проверь допустимость. Отделяй отмену, пустой массив, снятие последнего обязательного типа и отсутствие доступных вариантов. Сопоставь оба входа записи.

**P20-C** · Снятие последнего обязательного типа не выполняет DML. Отмена на повторном выборе не приводит к бесконечному открытию. Идентичный результат не меняет служебные типы.

[Kesco.Persons.Web/Controllers · DossierController.cs L234](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Web/Controllers/DossierController.cs#L234) · [Kesco.Persons.Web/Controllers · DossierController.cs L630](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Web/Controllers/DossierController.cs#L630) · [Kesco.Persons.Web/Controllers · PersonTypesAsyncController.cs L15](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Web/Controllers/PersonTypesAsyncController.cs#L15)

### [P21](tasks/P21.md) · Ответственные и признак «Личное»

В разных вызовах встречаются value/label и ID/Name. В досье возврат массива ведёт к команде записи, в поиске изменяется фильтр.

**Исправить.** Определи активный профиль конкретного окна Users. Сначала проверь весь ответ, затем замени локальный набор. Не своди неизвестный формат к пустому. В досье явно различай согласованную очистку и отмену, в поиске и новой карточке не меняй связи до команды владельца.

**P21-C** · При неверном элементе в середине, дубликате ID и пустом ответе прежние пары не потеряны. Из фильтра нет вызова Merge, в досье при подтверждённой замене один.

[Kesco.Persons.Web/Views · Search/Index.cshtml L410](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Web/Views/Search/Index.cshtml#L410) · [Kesco.Persons.Web/Views · Juridical/Index.cshtml L562](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Web/Views/Juridical/Index.cshtml#L562) · [Kesco.Persons.Web/Controllers · JuridicalController.cs L157](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Web/Controllers/JuridicalController.cs#L157) · [Kesco.Persons.Web/Controllers · DossierController.cs L274](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Web/Controllers/DossierController.cs#L274)

### [P22](tasks/P22.md) · Период действия и диалог новой карточки

Общий конвертер читает DateTime.Parse и пишет краткую культурную дату. Он встречается у периодов и дня рождения.

**Исправить.** Общий виджет диапазонов умеет листать периоды, но наличие скрипта не доказывает применение в карточке. Раздели дату без времени, локальное представление и UTC для момента изменения. Не применяй смещение часового пояса или поправку До к дню рождения. При старом текстовом вводе зафиксируй культуру, неизвестную дату отклони.

**P22-C** · Открытие → редактирование → повторное открытие в ru и et даёт тот же день. 03.04 и 04.03 не перепутаны, пустая дата не превращена в сегодня.

[Kesco.Persons.Web · STYLES/Scripts/kesco.daterange.js L20](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Web/STYLES/Scripts/kesco.daterange.js#L20) · [Legacy · Kesco.ComponentModel/Json/JsonShortDateConverter.cs L17](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.ComponentModel/Json/JsonShortDateConverter.cs#L17) · [Kesco.Persons.Web/Models · Naturals/PersonCard.cs L34](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Web/Models/Naturals/PersonCard.cs#L34) · [Kesco.Persons.Web/Models · Requisites/Requisites.cs L41](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Web/Models/Requisites/Requisites.cs#L41) · [Kesco.Persons.Web/Models · Link/PersonLink.cs L37](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Web/Models/Link/PersonLink.cs#L37)

### [P23](tasks/P23.md) · Дубли, совпадения и подтверждение

Старый диалог отдаёт ID и текст Confirmed либо псевдоним другого лица. Сравнение ID используется несколькими вызывающими формами по-разному.

**Исправить.** Возвращай явный исход. При выборе найденного лица в создании верни его вызывающему окну. При проверке досье не переключай Verified ни у одного лица и не меняй ID открытой карточки без явного перехода. Согласие привяжи к текущему снимку данных.

**P23-C** · Псевдоним Confirmed у другого лица, ID=0 у нового, закрытие без ответа и изменение данных до ответа не дают ложного подтверждения или повторной записи.

[Kesco.Persons.Web/Views · NaturalDuplicates/Index.cshtml L119](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Web/Views/NaturalDuplicates/Index.cshtml#L119) · [Kesco.Persons.Web/Controllers · JuridicalController.cs L251](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Web/Controllers/JuridicalController.cs#L251) · [Kesco.Persons.Web/Controllers · DossierController.cs L752](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Web/Controllers/DossierController.cs#L752)

### [P30](tasks/P30.md) · Контакты в досье и отметка актуальности

Скрипт сразу после dispatch обновляет секцию и закрывает окно. Повторно открываемая разметка может удерживать предыдущий sectionID. SQL вставляет ID лица, 0 и GETUTCDATE().

**Исправить.** Покажи конкретное лицо и набор, возьми ключ из контекста формы, проверь полномочия на момент подтверждения. На один клик одна команда. Только подтверждённый успех запускает обновление автора и даты. При неизвестном исходе действуй по DR-01.

**P30-C** · JS07. На задержанном ответе нет преждевременного чтения. Отказ не показывает успех. Последующее подтверждение для другого лица обновляет только его раздел.

[Kesco.Persons.Web · STYLES/Scripts/Kesco.SetActualContactWindow.js L85](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Web/STYLES/Scripts/Kesco.SetActualContactWindow.js#L85) · [Kesco.Persons.Web/Views · Dossier/Contacts.cshtml L43](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Web/Views/Dossier/Contacts.cshtml#L43) · [Kesco.Persons.Web/Controllers · DossierController.cs L61](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Web/Controllers/DossierController.cs#L61) · [Kesco.Persons.Web/Controllers · DossierController.cs L243](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Web/Controllers/DossierController.cs#L243) · [Kesco.Persons.BusinessLogic/DataAccess · ContactActualAccessor.cs L18](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.BusinessLogic/DataAccess/ContactActualAccessor.cs#L18) · [Kesco.Persons.Web/Models · Dossier/DossierViewModel.cs L645](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Web/Models/Dossier/DossierViewModel.cs#L645)

### [P31](tasks/P31.md) · Связанные лица и сотрудники в досье

Шаблон вложенных контактов существует. В модели вызов загрузки закомментирован. Запрос различает прямой контакт и контакт через родителя текущего лица.

**Проверить.** Не активируй загрузку по наличию SQL. Если потребитель подтверждён, проверь контекст родителя, права обеих сторон, разницу между ключом связи, лица, сотрудника и контакта, исключи смешение одинаковых ID из разных таблиц.

**P31-C** · При одинаковых числовых ID у разных сущностей переход, правка и отображение корректны. Неподтверждённая ветка не выполняет запрос и не раскрывает чужой контакт.

[Kesco.Persons.Web/Views · Dossier/LinksEmpls.cshtml L60](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Web/Views/Dossier/LinksEmpls.cshtml#L60) · [Kesco.Persons.Web/Models · Dossier/DossierViewModel.cs L650](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Web/Models/Dossier/DossierViewModel.cs#L650) · [Kesco.Persons.BusinessLogic/DataAccess · ContactAccessor.cs L74](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.BusinessLogic/DataAccess/ContactAccessor.cs#L74) · [Kesco.Persons.BusinessLogic/DataAccess · ContactAccessor.cs L91](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.BusinessLogic/DataAccess/ContactAccessor.cs#L91)

### [P32](tasks/P32.md) · Связь лиц и падежи

Разметка содержит прямой Save и попытку клика SubmitButton, отдельно submit с проверкой. В этом файле нет объявления такой кнопки. Два реальных запроса этим не доказаны.

**Исправить.** Сведи Enter и кнопку в один проверяемый обработчик. Устанавливай фокус на свободной стороне. Применяй ParentTypeID и ChildTypeID также при возврате из выбора, заново проверь пару перед записью.

**P32-C** · Невалидная пара отклонена по обоим путям. Одна подтверждённая связь создаётся ровно однажды, при изменении направления старое значение отвергнуто.

[Kesco.Persons.Web/Views · Link/Index.cshtml L108](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Web/Views/Link/Index.cshtml#L108) · [Kesco.Persons.Web/Views · Link/Index.cshtml L264](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Web/Views/Link/Index.cshtml#L264) · [Kesco.Persons.Web/Views · Link/Index.cshtml L288](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Web/Views/Link/Index.cshtml#L288) · [Kesco.Persons.Web/Models · Link/PersonLinkValidator.cs](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Web/Models/Link/PersonLinkValidator.cs)

### [P28](tasks/P28.md) · Сохранение лица, карточки и зависимых назначений

Общая команда переносит содержимое Model. При редактировании отдельных сущностей Check может быть истинен без отдельного окна дублей.

**Исправить.** Раздели серверную политику проверки, исходный Verified, подтверждение совпадения и разрешение менять поля. Составь таблицу допустимых полей на действие 0–3 и ветку лица. Запрещённые и отсутствующие данные не превращай в пустые значения.

**P28-C** · Для одной команды одновременно Enter и кнопка дают один цикл. Ожидаемые 2→1 и 2→3 различаются с повтором операции. Клиентское Confirmed само по себе не даёт прав.

[Legacy · Kesco.Web.Mvc.SharedViews/Views/Shared/AppCommon.cshtml L41](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Web.Mvc.SharedViews/Views/Shared/AppCommon.cshtml#L41) · [Legacy · Kesco.Web.Mvc.UI/Infrastructure/ModelControllerT.cs](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Web.Mvc.UI/Infrastructure/ModelControllerT.cs) · [Kesco.Persons.Web/Controllers · NaturalController.cs L224](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Web/Controllers/NaturalController.cs#L224) · [Kesco.Persons.Web/Controllers · JuridicalController.cs L206](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Web/Controllers/JuridicalController.cs#L206)

### [P24](tasks/P24.md) · Карточка физлица и создание ИП

Подсветка учитывает шесть полей, checkFioValid смотрит RU, валидатор требует имя или фамилию RU/Lat. Клиент способен очистить латинский вариант при очистке русского.

**Исправить.** Применяй групповое правило валидатора там, где оно активно. При создании предложи из text фамилию, имя и отчество, лишние части оставь видимыми для уточнения. Генерируй прямой и обратный порядок, инициалы, вариант Anna I. и один префикс ИП при ОПФ 91. Различай введённый вручную и вычисленный перевод.

**P24-C** · JS03–05. Отчества недостаточно, латинской фамилии хватает для этой группы. Очистка RU или поздний ответ fn_TransLit не затирают ручной перевод. Переход на 91 и обратно не удваивает префикс.

[Kesco.Persons.Web/Views · Natural/Index.cshtml L611](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Web/Views/Natural/Index.cshtml#L611) · [Kesco.Persons.Web/Views · Natural/Index.cshtml L701](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Web/Views/Natural/Index.cshtml#L701) · [Kesco.Persons.Web/Views · Natural/Index.cshtml L1048](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Web/Views/Natural/Index.cshtml#L1048) · [Kesco.Persons.Web/Views · Natural/Index.cshtml L1149](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Web/Views/Natural/Index.cshtml#L1149) · [Kesco.Persons.Web/Models · Naturals/PersonCardValidator.cs L94](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Web/Models/Naturals/PersonCardValidator.cs#L94)

### [P25](tasks/P25.md) · Исторические реквизиты физлица

InitFromCard присваивает ОПФ версии, затем InitFromPerson получает ОПФ по лицу без условия по периоду. Инициализация запускает обработчик очистки.

**Исправить.** Разметь источник каждого поля. В режиме версии используй принадлежность карточки и её код ОПФ. Для текущего состояния подтверди критерий выбора на дату. Не применяй очистку при первичной загрузке, смене языка или сбое справочника.

**P25-C** · Две версии с разными ОПФ возвращаются в обратном порядке. Правка только адреса старой версии не изменяет её ОПФ, текущую версию и скрытые коды.

[Kesco.Persons.Web/Models · Naturals/PersonModel.cs L78](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Web/Models/Naturals/PersonModel.cs#L78) · [Kesco.Persons.Web/Models · Naturals/PersonModel.cs L124](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Web/Models/Naturals/PersonModel.cs#L124) · [Kesco.Persons.BusinessLogic/DataAccess · PersonAccessor.cs L152](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.BusinessLogic/DataAccess/PersonAccessor.cs#L152) · [Kesco.Persons.Web/Views · Natural/Index.cshtml L912](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Web/Views/Natural/Index.cshtml#L912) · [Kesco.Persons.Web/Views · Natural/Index.cshtml L1201](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Web/Views/Natural/Index.cshtml#L1201)

### [P27](tasks/P27.md) · Вложенный и самостоятельный редактор реквизитов ЮЛ

Вложенный результат возвращает первую модель реквизитов. Строка периода зависит от краткого имени. Старая замена префикса ищет подстроку в любом месте названия.

**Исправить.** Применяй результат к той же карточке и территории. Подставляй или снимай только автоматический префикс в начале, не изменяй введённое вручную совпадение внутри названия. Верни фокус кнопке. Учитывай отдельно русское и латинское краткое название.

**P27-C** · Текст с повтором сокращения внутри сохранился. При смене страны в родителе старый ответ не применён. Отмена не меняет локальные реквизиты и период.

[Kesco.Persons.Web/Views · Shared/DisplayTemplates/Requisites.cshtml L151](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Web/Views/Shared/DisplayTemplates/Requisites.cshtml#L151) · [Kesco.Persons.Web/Views · Shared/DisplayTemplates/Requisites.cshtml L184](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Web/Views/Shared/DisplayTemplates/Requisites.cshtml#L184) · [Kesco.Persons.Web/Views · Requisites/Index.cshtml L245](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Web/Views/Requisites/Index.cshtml#L245) · [Kesco.Persons.Web/Views · Requisites/Index.cshtml L301](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Web/Views/Requisites/Index.cshtml#L301)

### [P26](tasks/P26.md) · Юридическое лицо и банковские реквизиты

Поисковый text инициализирует псевдоним нового ЮЛ. checkBunkFrom меняет модель до проверки формы. Территория передаётся вложенным реквизитам.

**Исправить.** Проверяй и очищай допустимые поля на копии команды после осознанной смены режима. При ошибке в другом поле не теряй исходное. Ответ банка применяй только к тому же запросу и актуальному режиму. Не перезаписывай SWIFT из отсутствующего поля.

**P26-C** · Переключение банк → обычное → ошибка → банк сохраняет ввод до подтверждения. Ответ поиска банка после смены режима проигнорирован. Открытие существующего ЮЛ с text не меняет псевдоним.

[Kesco.Persons.Web/Views · Juridical/Index.cshtml L421](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Web/Views/Juridical/Index.cshtml#L421) · [Kesco.Persons.Web/Views · Juridical/Index.cshtml L455](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Web/Views/Juridical/Index.cshtml#L455) · [Kesco.Persons.Web/Views · Juridical/Index.cshtml L481](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Web/Views/Juridical/Index.cshtml#L481) · [Kesco.Persons.Web/Views · Juridical/Index.cshtml L557](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Web/Views/Juridical/Index.cshtml#L557) · [Kesco.Persons.Web/Views · Juridical/Index.cshtml L724](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Web/Views/Juridical/Index.cshtml#L724)

### [P29](tasks/P29.md) · Проверка и снятие проверки лица

Видимый обработчик требует уровень 4. Ветка другого ID из диалога совпадений содержит закомментированный возврат. Рядом есть функция переключения устаревших индикаторов.

**Исправить.** Привяжи одну команду к явному желаемому состоянию. Если выбран дубль, верни понятный результат без изменения проверки. При подтверждении исходного лица снова сопоставь состояние и роль. Не переноси вторую подписку по имени старого элемента.

**P29-C** · При двойном клике и конфликте состояний нет обратного переключения. Отказ, выбор другого ID и закрытие диалога оставляют Verified и автора неизменными.

[Kesco.Persons.Web/Views · Dossier/Index.cshtml L117](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Web/Views/Dossier/Index.cshtml#L117) · [Kesco.Persons.Web/Views · Dossier/Index.cshtml L581](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Web/Views/Dossier/Index.cshtml#L581) · [Kesco.Persons.Web/Controllers · DossierController.cs L690](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Web/Controllers/DossierController.cs#L690) · [Kesco.Persons.Web/Controllers · DossierController.cs L752](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Web/Controllers/DossierController.cs#L752)

### [P33](tasks/P33.md) · Выбор связи и выбор контакта

Выбор места работы ограничен LinkTypeIDs=1. ЮЛ ограничивает ParentIDs и показывает Child, ФЛ ограничивает ChildIDs и показывает Parent. Поиск по ID использует отдельный путь.

**Исправить.** При пустом контексте отдельно проверь возможность выбора. После смены стороны пересчитай фильтры, список, видимую подпись и доступность старого ID. Валидируй, что выбранная связь принадлежит нужному лицу и типу.

**P33-C** · Одна и та же связь из ЮЛ и ФЛ показывает противоположную сторону при неизменном ключе. Связь другого типа через GetItem отклонена.

[Kesco.Persons.Web/Views · Contact/Index.cshtml L519](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Web/Views/Contact/Index.cshtml#L519) · [Kesco.Persons.Controls · DataAccess/PersonLinkSelectAccessor.cs](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Controls/DataAccess/PersonLinkSelectAccessor.cs) · [Kesco.Persons.Controls · Controllers/PersonContactSelectController.cs](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Controls/Controllers/PersonContactSelectController.cs) · [Kesco.Persons.Web/Models · Contact/ViewModel.cs L178](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Web/Models/Contact/ViewModel.cs#L178)

### [P35](tasks/P35.md) · Разбор телефона, коды страны и города

После смены кода страны, города и номера через задержку запускается AdjustPhone, затем UpdateContactText. Добавочный вызывает пересчёт отдельно.

**Исправить.** Объедини изменения одного ввода. Проверяй версию результата на обеих стадиях, учитывай добавочный, корпоративное значение и направление. Перед записью заверши проверку текущего ввода либо останови отправку с объяснением.

**P35-C** · При вводе добавочного во время нормализации итоговый текст содержит последний ввод. Быстрое сохранение не берёт старый номер. Пересчёт не вызывает звонка.

[Kesco.Persons.Web/Views · Contact/Index.cshtml L187](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Web/Views/Contact/Index.cshtml#L187) · [Kesco.Persons.Web/Controllers · ContactController.cs L168](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Web/Controllers/ContactController.cs#L168) · [Kesco.Persons.Web/Controllers · ContactController.cs L314](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Web/Controllers/ContactController.cs#L314)

### [P34](tasks/P34.md) · Редактор контакта, адрес и электронная связь

Предпросмотр обновляет ContactText по событиям адреса и OtherContact. Для 40–53 введённый ContactText становится OtherContact, у 54 используется OtherContact. PersonID запускает отдельную загрузку прав.

**Исправить.** Отдели вычисляемое представление от редактируемого текста. Проверяй принадлежность ответа к текущему лицу, связи, типу и версии ввода. При смене типа составляй команду только из разрешённых полей. Для DocView возвращай подтверждённые ID и текст.

**P34-C** · При переходе адрес → почта поздний адрес не меняет почту. Для 54 уходит своё значение. Ответ с уровнем доступа предыдущего владельца отвергнут.

[Kesco.Persons.Web/Views · Contact/Index.cshtml L173](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Web/Views/Contact/Index.cshtml#L173) · [Kesco.Persons.Web/Controllers · ContactController.cs L82](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Web/Controllers/ContactController.cs#L82) · [Kesco.Persons.Web/Controllers · ContactController.cs L286](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Web/Controllers/ContactController.cs#L286) · [Kesco.Persons.Web/Controllers · ContactController.cs L314](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Web/Controllers/ContactController.cs#L314) · [Kesco.Persons.BusinessLogic/DataAccess · ContactAccessor.cs L129](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.BusinessLogic/DataAccess/ContactAccessor.cs#L129)

### [P36](tasks/P36.md) · Сотрудник внутри досье и отдельная страница

Оба известных входа грузят UserProxy. В отдельном общем шаблоне есть фото, расширенные поля, группы смен, руководитель, роли по лицам, проход, контакты, места и замещения.

**Проверить.** Составь перечень реально видимых блоков Users. В общей модели проверь Status=3, общий сотрудник без PersonID, участник группы, accessCardEmployee и область компании. Отдельно учти группировку по роли и устранение повторов контактов по Icon, Contact, InDictionary внутри группы.

**P36-C** · Два профиля с разными правами и три состояния сотрудника сверены по видимым блокам. Отсутствие связи с физлицом не означает ошибку и не даёт прав на расширенные поля.

[Kesco.Persons.Web/Views · Employee/Index.cshtml L69](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Web/Views/Employee/Index.cshtml#L69) · [Kesco.Persons.Web/Views · Dossier/Index.cshtml L58](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Web/Views/Dossier/Index.cshtml#L58) · [Kesco.Persons.Web/Controllers · DossierController.cs L805](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Web/Controllers/DossierController.cs#L805) · [Legacy · Kesco.Employees.Controls/Views/Shared/DossierEmployeeInfo.cshtml L295](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Employees.Controls/Views/Shared/DossierEmployeeInfo.cshtml#L295) · [Legacy · Kesco.Employees.Controls/Models/Dossier/ViewModel.cs L181](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Employees.Controls/Models/Dossier/ViewModel.cs#L181)

### [P37](tasks/P37.md) · Рабочее место и действия Users

Прямой AddLoc и отдельный сценарий проверки соседей отличаются. Старый INSERT проверяет расположение и существующую пару. Общая модель сверяет роли 31, 43, 32 с областью компании. В Clayzor есть EmployeeWorkplace.Check.

**Исправить.** Пройди действующий маршрут Users. Для двух разных сменных групп проверь запрет, для вступления в группу и совместной работы проверь подтверждение. Отдельно проверь общего сотрудника, организованное место, исчезнувшее расположение и отсутствие изменений. Сверь права на сервере. Не копируй прямую вставку.

**P37-C** · Отмена вопроса и запрет не ведут к записи. При изменении состава места до подтверждения требуется актуальная проверка. Ошибка сохранения не трактуется как успех по завершению запроса.

[Kesco.Persons.Web/Views · Dossier/Index.cshtml L37](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Web/Views/Dossier/Index.cshtml#L37) · [Legacy · Kesco.Employees.Controls/Views/Shared/DossierEmployeeInfo.cshtml L128](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Employees.Controls/Views/Shared/DossierEmployeeInfo.cshtml#L128) · [Legacy · Kesco.Employees.Controls/Controllers/EmployeeSelectController.cs L240](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Employees.Controls/Controllers/EmployeeSelectController.cs#L240) · [Legacy · Kesco.Employees.BusinessLogic/DataAccess/EmployeeAccessor.cs L163](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Employees.BusinessLogic/DataAccess/EmployeeAccessor.cs#L163) · [Legacy · Kesco.Employees.BusinessLogic/DataAccess/EmployeeAccessor.cs L232](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Employees.BusinessLogic/DataAccess/EmployeeAccessor.cs#L232) · [Clayzor.Lib.Entities · Inventory/EmployeeWorkplace.cs L49](https://github.com/Postnn/Clayzor.Lib.Entities/blob/191bc674f863277e03e4eb9aaec689f83a65e8f3/Inventory/EmployeeWorkplace.cs#L49) · [Kesco.App.Web.Users · Components/Pages/Workplace.razor L151](https://github.com/Postnn/Kesco.App.Web.Users/blob/6cca0e4b58dd17292d88dcba459a44718e80b37e/Components/Pages/Workplace.razor#L151)

### [P39](tasks/P39.md) · Удаление лица с заменой и без неё

Раздельные области сравнения обновляются только при непустых ID. Старая правая карточка может остаться на экране после очистки выбора.

**Исправить.** Раздели удаление без замены и с заменой. При смене любого ID немедленно убери несоответствующую карточку и сбрось подтверждение. Блокируй окончательное действие при загрузке, ошибке и потере доступа. Для удаления без замены нужен отдельный осознанный выбор. Подтверждение, отмена и крестик окна взаимоисключающие.

**P39-C** · Замена Б → В → очистить, ответы в обратном порядке. Ни одно устаревшее досье не видно, подтверждение для Б недействительно, очистка не удаляет лицо.

[Kesco.Persons.Web · STYLES/Scripts/kesco.common.js L328](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Web/STYLES/Scripts/kesco.common.js#L328) · [Kesco.Persons.Web/Views · Dossier/Delete.cshtml L82](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Web/Views/Dossier/Delete.cshtml#L82) · [Kesco.Persons.Web/Views · Dossier/Delete.cshtml L101](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Web/Views/Dossier/Delete.cshtml#L101) · [Kesco.Persons.Web/Controllers · DossierController.cs L73](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Web/Controllers/DossierController.cs#L73)

### [P40](tasks/P40.md) · Старые точки входа и остаточные зависимости

Сходные имена обработчиков вводят в заблуждение. DialogResultHandler отвечает на version, фактическое представление результата загружается другим путём.

**Проверить.** Для каждой старой ссылки установи адрес, обработчик, зарегистрированный маршрут, формат и клиента. Убедись, что остались только действительно вызываемые входы. Проба версии не заменяет тест окна. Признак hideOldVer ограничь цепочкой вызова. Изменение его в одной вкладке не должно менять навигацию в другой или влиять на полномочия.

**P40-C** · Отдельно проверены возврат значения, обновление секции и запрос версии при подтверждённом потребителе. Нет ложного PASS по HTTP 200.

[Legacy · Kesco.Web.Mvc.SharedViews/Views/Shared/_Layout.cshtml L5](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Web.Mvc.SharedViews/Views/Shared/_Layout.cshtml#L5) · [Kesco.Persons.Web/Views · Dossier/Contacts.cshtml L26](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Web/Views/Dossier/Contacts.cshtml#L26) · [Legacy · Kesco.Web.Mvc.UI.Controls/DialogResultHandler.cs](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Web.Mvc.UI.Controls/DialogResultHandler.cs) · [Legacy · Kesco.Web.Mvc.UI/Infrastructure/ControllerEx.cs L412](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Web.Mvc.UI/Infrastructure/ControllerEx.cs#L412) · [Legacy · Kesco.Web.Mvc.SharedViews/Views/Shared/DialogResult.cshtml L43](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Web.Mvc.SharedViews/Views/Shared/DialogResult.cshtml#L43)

### [S01](tasks/S01_Search.md) · Search

Веб-поиск, подсказка и XML имеют отдельные параметры и пределы.

**Сохранить.** Прогони одни данные с 9, 10, 12 и 13 совпадениями, отдельно зафиксируй ограничения и признаки переполнения каждого входа.

**S01-C** · Изменение общей функции поиска не привело к усечению XML по лимиту подсказки.

[Kesco.Persons.Web/Views · Search/Index.cshtml L149](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Web/Views/Search/Index.cshtml#L149) · [Kesco.Persons.Controls · Controllers/PersonSelectController.cs L70](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Controls/Controllers/PersonSelectController.cs#L70)

### [S16](tasks/S16_Contact.md) · Contact

Веб-предпросмотр и SOAP используют разные функции форматирования контакта.

**Сохранить.** Сопоставь один адрес без индекса, с кириллицей и двумя написаниями города. Сравни каждую реализацию с её собственным эталоном.

**S16-C** · Расхождение между двумя форматами объяснено. Запрос предпросмотра не записывает контакт и не заменяет SOAP-договор.

[Kesco.Persons.BusinessLogic/DataAccess · ContactAccessor.cs L129](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.BusinessLogic/DataAccess/ContactAccessor.cs#L129) · [Kesco.Persons.Web/Controllers · ContactController.cs L314](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Persons.Web/Controllers/ContactController.cs#L314)

### [Q01](tasks/Q01.md) · Сквозная приёмка и проверка потерь

Автоматическая проверка файлов и пробы старого JavaScript не доказывают работу целевого приложения.

**Проверить.** Сверь все строки 04_Client_Review.md с фактическими тестами. Для исправлений укажи пример до и после. Для неподтверждённых путей докажи отсутствие включения. Повтори проверки общих компонентов в их приложениях-потребителях.

**Q01-C** · Представлены раздельно результаты JS01–10, тестов Clayzor и проверки стенда. Не осталось ложных успехов по таймауту, изменению настроек и удалению истории.

[Legacy · Kesco.Web.Mvc.SharedViews/Views/Shared/DialogResult.cshtml L43](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/blob/20eb6b4fe7a410a3ae3350967151f177886db2a7/Kesco.Web.Mvc.SharedViews/Views/Shared/DialogResult.cshtml#L43) · [Clayzor.Lib.Entities · SQLQueries.cs L295](https://github.com/Postnn/Clayzor.Lib.Entities/blob/191bc674f863277e03e4eb9aaec689f83a65e8f3/SQLQueries.cs#L295)

### [Q02](tasks/Q02.md) · План переключения и обратного перехода

Переключение старого входа может вернуть другую семантику записи.

**Проверить.** В план возврата внеси обмен результатами с Users, рабочие места, замещения, настройки и номер для звонка. Зафиксируй источник записи на каждом этапе. Переключение не должно повторять внешнее действие или удалять историю.

**Q02-C** · Повторно открытая старая карточка показывает исходную историю. Во время обратного перехода нет второй команды, звонка или удаления.

[Kesco.App.Web.Users · Components/Pages/Workplace.razor](https://github.com/Postnn/Kesco.App.Web.Users/blob/6cca0e4b58dd17292d88dcba459a44718e80b37e/Components/Pages/Workplace.razor) · [Clayzor.Lib.Entities · Inventory/EmployeeReplacement.cs L80](https://github.com/Postnn/Clayzor.Lib.Entities/blob/191bc674f863277e03e4eb9aaec689f83a65e8f3/Inventory/EmployeeReplacement.cs#L80)
