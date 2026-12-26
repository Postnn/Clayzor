# Q01 · Срез f62322e

| Этап | Контрольные наборы · успешно/всего в общем прогоне |
|---|---|
| P01 | UsersDialogTests 9/9, PersonDossierP11Tests 9/9, PersonEntryP40Tests 5/5 |
| P02 | PersonEntryP40Tests 5/5 |
| P03 | PersonAccessDataTests 5/5, PersonSoapTests 95/95 |
| P04 | PersonAccessDataTests 5/5, PersonAccessGuardTests 5/5, PersonAccessPolicyTests 25/25 |
| P05 | PersonDialogTests 6/6, PersonEntryP40Tests 5/5, PersonSearchR4ReturnTests 4/4 |
| P06 | PersonSettingsTests 11/11, PersonSearchR4SettingsTests 6/6 |
| P07 | PersonSearchQueryTests 13/13, PersonSearchFormTests 61/61 |
| P08 | PersonSearchFormTests 61/61, PersonSearchR4ReturnTests 4/4 |
| P09 | PersonSelectionP09Tests 18/18, PersonSelectionSessionTests 6/6 |
| P10 | PersonSearchP10Tests 11/11, PersonLookupTests 13/13 |
| P11 | PersonDossierP11Tests 9/9 |
| P12 | PersonDossierP12Tests 15/15, PersonsGoalP21P12RegressionTests 12/12 |
| P13 | PersonDossierP13Tests 21/21, PersonDossierP15Tests 5/5 |
| P14 | PersonDossierP14Tests 4/4 |
| P15 | PersonDossierP15Tests 5/5 |
| P16 | PersonReceivableP16Tests 8/8, PersonDossierP13Tests 21/21 |
| P17 | PersonLogoP17Tests 5/5 |
| P18 | PersonArchiveP18Tests 5/5, PersonDossierP13Tests 21/21, StoreEntryTests 29/29 |
| P19 | PersonThemeTests 23/23, PersonTypeSelectionTests 7/7 |
| P20 | PersonTypeWriteTests 5/5 |
| P21 | PersonResponsibleP21Tests 8/8, PersonsGoalP21P12RegressionTests 12/12 |
| P22 | PersonCardPeriodTests 10/10, PersonLinkedSectionsTests 15/15 |
| P23 | PersonDuplicatePolicyTests 4/4, PersonCardSaveTests 6/6 |
| P24 | NaturalPersonFormTests 29/29, NaturalPersonRulesTests 13/13 |
| P25 | NaturalPersonRulesTests 13/13, PersonCompositeSaveTests 12/12, Issue159R2FollowupTests 11/11 |
| P26 | JuridicalBankSessionTests 8/8, JuridicalFormR2Tests 14/15, Issue159R2SecurityTests 2/2 |
| P27 | RequisitesFormTests 3/3, JuridicalFormR2Tests 14/15, JuridicalPersonRulesTests 6/6 |
| P28 | PersonCardSaveTests 6/6, PersonCompositeSaveTests 12/12 |
| P29 | PersonVerificationDataTests 4/4, PersonDuplicatePolicyTests 4/4 |
| P30 | PersonContactActualTests 6/6 |
| P31 | PersonLinkedSectionsTests 15/15 |
| P32 | PersonLinkDataTests 10/10, PersonLinkFormTests 11/11 |
| P33 | PersonLookupSelectDataSourceTests 4/4 |
| P34 | PersonContactRulesTests 4/4, ContactFormR2Tests 10/10, Issue159R2ContactRemainingTests 6/6 |
| P35 | PersonPhoneDataTests 7/7, ContactFormR2Tests 10/10, Issue159R2FollowupTests 11/11 |
| P36 | EmployeeDetailsP36Tests 6/6, UsersAccessR2Tests 5/5, UsersDialogTests 9/9 |
| P37 | WorkplaceP37Tests 5/5, WorkplaceFormP27Tests 1/1, UsersDialogTests 9/9 |
| P38 | PersonEmployeeComparisonP38Tests 4/4 |
| P39 | PersonDeleteDataP39Tests 6/6, PersonDeleteSessionP39Tests 5/5, PersonDeleteDialogP39Tests 7/7 |
| P40 | PersonEntryP40Tests 5/5, PersonDossierP15Tests 5/5, PersonSearchR4ReturnTests 4/4 |
| P41 | PersonSoapTests 95/95, PersonEntryP40Tests 5/5 |
| P42 | PersonSearchFormTests 61/61, PersonContactActualTests 6/6, NaturalPersonRulesTests 13/13 |
| P43 | PersonSelectionP09Tests 18/18, PersonSelectionSessionTests 6/6 |
| P44 | PersonContactP44Tests 20/20, PersonContactActualTests 6/6 |
| P45 | EmployeeReplacementHistoryTests 2/2, UsersAccessR2Tests 5/5, UserFillingR2Tests 6/6, Issue159R2FollowupTests 11/11 |

## Граница проверки

Clayzor f62322e01bfc709a94765a78e1a81fd150ffc0ed. 45 этапов P выше и 16 S в S01-S05.md и S06-S16.md. S01–S16 проверялись общим набором PersonSoapTests 95/95 и PersonSoapP41.py 16/16, это разные уровни. Результаты в таблице пересекаются. Они служат указателем на наборы, а не утверждением о полном покрытии этапа. Checks.csv содержит 163 отдельных критерия и 56 E. В объём #162 входят ровно 59 критериев P17, P38–41, S01–16, P16, P18, P44 и Q01–02. Отдельные отметки PASS, унаследованные от прежних этапов, относятся к указанным в строках версиям и границам.

В Progress.csv восстановлены P24 и 10 этапов [принятого #159](https://github.com/Postnn/Clayzor/issues/159#issuecomment-8093738895). По коду и тестам проверены владельцы операций и наличие потребителей, перечислены незакрытые ветви в Checks.csv. Материалы #157 не дают оснований возобновлять проверку всего #159 R2. P28-B остаётся IMPLEMENTED. Замещения EmployeeReplacement.SaveAsync с delete=true не применять для завершения периода. Особое внимание P45-A, право редактирования истории и реальное поведение триггеров не установлены.

## Проверки

- Windows, .NET SDK 11.0.101, net10.0. `dotnet build Clayzor.sln -c Release --no-restore` — код 0, 248 предупреждений. В том числе в профиле UI видны предупреждения NuGet. Зависимости не обновлялись.
- `dotnet test tests/Clayzor.Lib.Web.Controls.Tests -c Release --no-build --filter 'FullyQualifiedName!~Browser'` — код 1. q01full.trx, 4405 прошли, пропущен StoreSoapContractTests.Framework, один сбой JuridicalFormR2Tests.Pe014RequisitesDeleteUserWaitCannotContinueOnAnotherCard. На том же составе отдельный фильтр FullyQualifiedName~Pe014RequisitesDeleteUserWaitCannotContinueOnAnotherCard — код 0, 1/1. [PE-032](https://github.com/Postnn/Clayzor/issues/157#issuecomment-8103905005). Сбой до проверки удаления не закрыт изолированным повтором.
- `python -X utf8 -I scripts/agents/ClayzorUiCheck.py scan src/Kesco.App.Web.Persons` — 50 файлов, 0 ошибок, 10 сигналов. UI12 касается локальной печати, UI23 требует проверки групп действий редакторов, UI26 относится к смене состояния при ожидании в поиске. Команды run --profile persons --dotnet и run --profile users --dotnet — код 0, контракты 114 и 20, .NET 14 и 9, Node 54 в одном наборе. Ничего не суммировать.
- `node promts/Persons_Clayzor_Migration/evidence/replay.cjs C:/CLAYZOR_LEGACY/Kesco.App.Web.Mvc.Persons` — код 0, 10 совпадений с извлечёнными исходными фрагментами 20eb6b4. Это воспроизведение старых ошибок на модели.

| JS | Legacy | Clayzor и оставшийся пробел |
|---|---|---|
| 01 | 1,2,4 дают 7 | AdditionalFiltersBuildLegacyParameters, маска в PersonSearchFilters |
| 02 | 1,1 дают 2 | OR в фильтре. MasksAndSpecialValuesKeepLegacyMeaning не воспроизводит повтор события |
| 03 | Анна Ивановна и инициалы | NaturalPersonRules.Nickname, группа имени. Сверить точный список |
| 04 | Anna Ivanovna, инициалы, Anna I. | IpPrefixAndNicknameVariantsAreStable проверяет вариант, не весь массив |
| 05 | Одно отчество не создаёт подпись | MiddleNameOnlyStopsBeforeSave |
| 06 | Ключ S7 остаётся после очистки 7 | HistorySequenceDropsStaleResults и OldRefreshFinallyKeepsNewRegistration. Открыта поздняя выдача вопреки отмене с последующим раскрытием |
| 07 | refresh и close до результата | ConfirmActualAsync ждёт подтверждения. Требуется задержать саму запись и сменить владельца |
| 08 | 15 января сохраняется | DateFormatsAreStrict |
| 09 | 31 января сдвигает 15 января на февраль | TryParseExact не использует день запуска |
| 10 | 31 февраля становится 3 марта | InvalidDateRejectedAndEpochIsExplicit |

Проверка внешнего стенда BLOCKED. Владельцам Persons, Users, Inventory и Locations нужно открыть связанные формы под двумя профилями в двух окнах на 1920×1080 и ширине 320–480. Проверить права при повторном входе, Tab, фокус, ACK, reconnect, отсечку текста, печать и время загрузки при одинаковых данных. Для DS_user, DS_person, DS_doc, DS_Buh проверить эффективную Windows-идентичность, снимки прав и результаты на изолированной БД. Владельцам DocView, телефонии и SOAP подтвердить адреса, версии, ответы и обработку отказов до смены исполнителя. Не проверялись настоящие транзакции, IIS и геометрия. Q01 остаётся BLOCKED.

Дополнительные сигналы UI04 и UI24 относятся к фокусу, изменению размера и достижимости строк Home. Проверить на стенде во всех плотностях.

## После исправлений GOAL 02

[Итоговый состав, адресные проверки и оставшиеся ограничения](GOAL02_Final.md). Приведённые выше результаты относятся к прежнему срезу.
