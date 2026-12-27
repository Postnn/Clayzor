# P30 · Контакты в досье и отметка актуальности

Дата: 20.12.2026.

## Реализация

- Contacts группируются по Caption внутри текущего TabId. Для Order/типов 20–39 LinkText разбирается по U+001F на подпись и телефон; остальные типы не получают это правило. Вывод текстовый, исходящие вызовы P44 не добавляются.
- Редактирование использует `PersonAccessPolicy.CanEditContact`: уровень от 2 вместе с порогом либо уровень от 1 с ChangedBy=CurrentUser.Id. Два пользователя одного уровня получают разные права на строку.
- `ContactActualData.ReadAsync` проверяет доступ и читает последнего автора/UTC-дату из КонтактыАктуальность с отображаемым именем из Инвентаризации.
- `ConfirmAsync` в транзакции повторно проверяет положительный уровень и вставляет ровно одну запись с фактическим CurrentUser.Id и GETUTCDATE(). Прежний автор 0 не копируется. Неправильное число затронутых строк и ошибка отклоняют успех.
- `PersonDossierSections.ConfirmActualAsync` использует общий ConfirmDialog. До подтверждения SQL нет; отмена не вызывает вставку/refresh; Saving блокирует повторный вызов. Только подтверждённый успех вызывает Refresh текущей секции и сообщение об успехе.
- Пустая Contacts доходит до специализированного блока и показывает актуальность вместо потери команды. Другое лицо использует свой PersonId и sectionId; глобального refreshedSectionId нет.

## Проверки

`PersonContactActualTests` — **5 passed**:

- `ChangedByDistinguishesUsersAtSameLevel`: ChangedBy 4/5 при уровне 1 различаются; уровень 2 требует порог; уровень 0 запрещён.
- `ConfirmUsesActualAuthorAndUtc`: INSERT содержит CurrentEmployeeId=4 и GETUTCDATE(), нет прежнего нулевого автора; Commit=1.
- `CancelDoesNotInsertOrRefresh`: реальный IDialogService, отмена сохраняет число SQL-команд и не создаёт INSERT.
- `ConfirmationIsSingleAndRefreshesCurrentSection`: телефонный LinkText разобран; до подтверждения SQL нет; повторный вызов не создаёт вторую операцию; одна вставка, refresh и новый автор без MudAlert.
- `InsertFailureRollsBackWithoutSuccess`: ошибка INSERT даёт Rollback=1/Commit=0 и не считается успехом.

Release — **0 ошибок**. Общий набор без Browser — **3158 passed, 0 failed, 0 skipped**.

Read-only DS_person выполнил ContactActualData.ReadAsync для лица 5. Chrome на Release 5024 показал Contacts без MudAlert. Вставка на рабочем стенде не выполнялась: автор/дата/rollback подтверждены транзакционной фикстурой. Временные пробы, Chrome/профиль и Persons остановлены/удалены. IIS, пакеты, рабочие данные и роли не менялись.

## PE-072 и проверка после третьего merge

На компоненте воспроизведён отказ `ConfirmAsync=false` после удаления последнего контакта другим сеансом: прежняя строка оставалась без обратной связи. До исправления `LastContactGoneRefreshesDossierWithoutRetry` падал из-за отсутствия Snackbar.

`ConfirmActualAsync` теперь различает начальное наличие строки и актуальность владельца после записи. При false раздел перечитывается один раз и выдаётся Warning «Актуальность контактов не подтверждена. Раздел обновлён.»; при успехе — Success. Ручной Refresh Contacts во время записи закрыт и в разметке, и в обработчике. Поздний ответ проверяет PersonId, сотрудника и ревизию.

`PersonContactActualTests` дополнен проверками false, ошибки Refresh, AccessLevel=0, смены PersonId 7→8 и Employee 4→5, успеха и блокировки повторного клика. Подтверждённые операции содержат исходные PersonId=7 и EmployeeId=4. Реальные метаданные `КонтактыАктуальность`, автор, UTC и число строк в БД остаются BLOCKED.
