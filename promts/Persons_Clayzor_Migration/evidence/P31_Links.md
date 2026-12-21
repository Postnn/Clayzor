# P31 · Связанные лица и сотрудники в досье

Дата: 21.12.2026.

## Реализация

- Links и LinksEmpls получили специализированный вывод. `Id` используется для правки связи, `Link` — для перехода и PersonInfoHint связанного лица. Одинаковые подписи не смешивают ключи.
- `ПунктыМенюЛиц.Работники=11` и `Места_работы=12` подтверждены read-only запросом к ПунктыМенюЛиц; обе записи используют LinksEmpls. `PersonDossierData` объединяет эти TabId в LinkedUsersUnder без объединения по подписи или Link.
- LinksEmpls сортируется по LinkText+Field без учёта регистра. Order=200 показывает «Нет сотрудника.», Order=300 — «У сотрудника нет должности.». Остальные Order не меняются.
- Частичный Refresh заменяет только текущий снимок и не создаёт дубликатов. Переход и правка используют штатные окна, возврат обновляет исходный раздел.
- Доступ связанного лица проверяется PersonInfoData отдельно; при уровне 0 подробности/сотрудник не раскрываются. Закомментированная legacy-загрузка вложенных контактов не активирована. GetContactsForPersonLinks не вызывается.

## Проверки

`PersonLinkedSectionsTests` — **3 passed**:

- `LinksUseLinkForNavigationAndIdForEdit`: одинаковые подписи ведут к Link 7/8, редактор получает Id=101 и sectionId=10, а не связанный ID.
- `LinkedUsersCombineTabsAndRefreshWithoutDuplicates`: строки 11/12 присутствуют вместе, сообщения 200/300 видны, после Refresh остаются только новые ID 102/103 без дублей; вложенного SQL нет.
- `HiddenLinkedPersonDoesNotRevealHint`: при AccessLevel=0 PersonInfo остаётся null, сотрудник/подробности не появляются.

Release — **0 ошибок**. Общий набор без Browser — **3161 passed, 0 failed, 0 skipped**. Read-only `PersonDossierData.ReadAsync` на действующем DS_person прошёл с положительным доступом. Chrome на Release 5024 загрузил секции досье без MudAlert.

Временные metadata/Chrome-пробы и профили удалены, Persons остановлен. IIS, пакеты, рабочие данные и роли не изменялись.
