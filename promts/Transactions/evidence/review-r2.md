# Transactions #175 — corrective R2 по Review Codex 8283722599

Проверенный опубликованный код и gitlinks: Clayzor `45c9fa231813a2fc6739245d1bb21d906be7c171`, Transactions `9fa62505fbee1be082fce87950e4641ba3e87ed0`, Entities `96b566b84520be4332c523048a116bcbb0d18a46`, DBSelect `d8f61aeeebe4705d08b57fa8c8e187ccc87a4495`, Tests `9335a63b38235216bddc696c6bd515df58b50e17`, BProjects `1d13955741d050963634f488aa10b88cd2c59462`, Launcher `9ce13c0b9ae3c1f81892cd17d7404f117a837b09`.

Статусы означают реализацию и доступные проверки, не VERIFIED. Нужна повторная независимая приёмка Codex. Реальные SQL Server DML/триггеры/роли и dirty browser под правом записи остаются открытыми.

| ID | Исправление и повтор сценария | Доказательство и остаток |
|---|---|---|
| R01 | Базовая чистая Release воспроизвела 22 CS0234/CS0246; `ProjectSelectDataSource.cs` включён в DBSelect | Новая чистая GitHub-копия: restore и Release 0 ошибок; `published-release.log` |
| R02 | Глобальная/локальная роль проверяется у original/target раздельно; Employee обновляется перед DML; Actor=CurrentUser.Id | `SavePublic_RoleScopeIsCheckedOnOriginalAndTarget`, `SavePublic_RevokedRoleBeforeDmlIsRejected`: 0 DML при отказе. Реальные замещения и представление открыты |
| R03 | CurrentPage/All/Selected заново проверяют CanBrowse и ProjectGuard | `SearchExport_RevokedBrowseDoesNotReleaseCachedPage`: кэш не выдаётся после отзыва. Настоящий XLSX/print под Windows-ролью открыт |
| R04 | SQL шапки соответствует позиционному `SourceHeader`; типы документов и банки читаются через SQLQueries | Dapper/lookup tests. Браузерное открытие документа на стенде открыто |
| R05 | Payment Fill не получает повторную ручную конвертацию; document-write сохраняет AmountRub/Resource/Quantity | `PaymentPlan_RubRateTwoPreservesDocumentRubResourceAndQuantityForWrite`: Amount=50 УЕ, AmountRub=100, Resource=183, Quantity=100. D09 не решался |
| R06 | Только допустимые системные склады `-1/-3`; произвольные отрицательные ID запрещены; ресурс 0 не создаёт ограничение | PaymentPlan/StoreQuery tests. INSERT и lock hints на SQL Server открыты |
| R07 | Consent привязан к документу и отсортированным существующим Transaction ID; дубль перепроверяется внутри Serializable до DML | `SavePublic_DuplicateCompositionRequiresCurrentConsent`: изменённый/пустой состав не даёт согласия. Реальные два окна и range-lock открыты |
| R08 | Ошибка, отмена, Deferred и несогласованный восстановленный draft устанавливают stale guard | `FinOpWrite_FailedOrDeferredFillBlocksSingleSave`: запись останавливается до DML. D09 остаётся Deferred |
| R09 | Полный граф корректировок отклоняет ветви/merge/циклы/невзаимность; ReplaceSet сверяет версии и полный состав до DELETE | CorrectionChain/ReplaceSet rollback tests. Реальный откат открыт; D10 не решался |
| R10 | Корневые legacy URL-ограничения применяются вне пользовательского дерева; посторонние ключи игнорируются | SearchEntry/SearchUrl tests, включая fixed document/person/currency после Reset. SQL/браузерные варианты открыты |
| R11 | Пустые группы удаляются; Reset восстанавливает только видимый период, fixed URL сохраняются | `EmptyNestedGroups_ArePrunedWithoutDroppingKnownConditions`. Полный ClayFilterDialog в браузере открыт |
| R12 | Период — один двухграничный ColumnFilter; несколько Date leaves дают нейтральный Custom; picker синхронизирован | `SearchPeriod_UsesOneTwoClauseLeafForLeapDay` и tests удаления/редактирования. Удаление чипа в браузере открыто |
| R13 | Полный каталог 0–13 отделён от видимости; сохранение не читает устаревший grid | `SearchPreferences_FullCatalogSurvivesAndVisibilityIsSavedWithoutStaleGrid`. DnD/отмена/повторный вход открыты |
| R14 | Кнопки и подписи компаний/проектов имеют разные ключи | `Extraction_AddRemoveTwoCompaniesAndProjectsAndBuildReport`: добавление, повтор, удаление и URL. Профиль 67 и внешний отчёт открыты |
| R15 | Источники создаются после модели; ApplyType обновляет оба контекста, включая ресурс одной группы | Lookup/FinOp tests и проверка цепочки. Первый/повторный подбор на SQL-данных открыт |
| R16 | Quantity/Resource видимы вне ручной нормализации 1/61–63; обязательность сохранена | Валидация и профиль 226/226. Ввод всех типов и фактическая группа на стенде открыты |
| R17 | Без CanUseProjects проектные контролы не попадают в DOM; сервер сохраняет скрытые ID | Кодовый путь и write tests. Отзыв права в открытом браузере открыт |
| R18 | Ошибка чтения очищает строки/итоги и возвращает false; последняя пустая страница перечитывается один раз; ACK только explicit true | SearchRead/FinOpDelivery tests. Два настоящих окна и потеря ACK открыты |
| R19 | Ошибочный адрес даёт чистое состояние; Reset повторно разбирает URL; Cancel закрывает без DML | `FinOpInvalidEntry_CleanStateAllowsRefreshAndCloseWithoutDml`. Временный SQL-сбой и window.close/fallback открыты |
| R20 | Excel Amount — nullable decimal; смешанные валюты получают отдельную колонку; print не добавляет ColumnId=100 | `ExcelAmount_IsNumericWithFullPrecisionAndSeparateUnit`, повторное чтение XLSX: 10.0001+0+2.5002=12.5003. Скачивание в браузере открыто |
| R21 | CPMode caption соответствует исполняемой инверсии Q36 | `CrossProjects_CaptionMatchesInvertedExecutableCondition`; Q01–Q46 не менялись |
| R22 | Договор 2176/2237 отделён от приложения; annex не наследуется по умолчанию | `Link(... contract:true, annex:false)` и Additional tests. Полный FillAsync на реальных связях открыт |

## Дополнительные замечания и независимое ревью

- Добавлен `TransactionUpdateSet`: существующий документный набор обновляет основную строку со стабильным ID и добавляет дополнительные без DELETE; CanEdit + CanCreate, CanDelete не требуется. Проверены публичный отказ без CanUpdate, ProofDocumentId=null, ChangedAt=null у неизменённой основной строки, sibling duplicate и Unknown IDs.
- Project leaves требуют доступные ID; project-name подделка отклоняется. Проектные ID/подписи очищаются в строках и экспорте при отсутствии права.
- FinOp получил меню, Presence только для сохранённого ID, точный loan switch, Persons/Stores/BProjects CLID 28/23/24 и повторную проверку выбора. Непринятый ввод читается при переходе; возврат к исходному значению чист; draft registration закрывается и при чистом уходе; cleanup failure блокирует переход; недоставленный result/ParentRefresh имеет явный выбор. Pending сохраняется при отмене второго диалога, ошибке cleanup и ошибке JS-закрытия.
- Документные create/view/search и справка fail-closed при отсутствующих настройках. В поставляемой конфигурации `URI_doc_form`, `URI_doc_search`, `Transactions:DocumentCreateReturn` и `URI_wiki_help` не заданы; соответствующие внешние сценарии не подтверждены.
- Независимый `agent-7` выполнил несколько read-only проходов. Найденные контрпримеры UpdateSet, навигации, HasRaw, cleanup и ACK исправлены и повторены. Финальная сверка опубликованных SHA не нашла блокера; это не VERIFIED.
- SQL и рабочие данные, триггеры, общие ClayGrid/ClayTree и IIS не изменялись. Vacation, Payments, SZ и чужой Launcher diff не включены.

## Проверки чистой опубликованной копии

Копия `build/goal-175/published-clayzor` получена из GitHub `kimi`, `git submodule update --init --recursive`; до сборки `git status` чистый, шесть gitlinks равны HEAD сабмодулей.

- `dotnet restore Clayzor.sln`: успех; предупреждения NuGet сохранены в `published-restore.log`.
- `dotnet build Clayzor.sln -c Release --no-restore`: **0 ошибок**, 414 предупреждений; `published-release.log`.
- Профиль Release `FullyQualifiedName~Transactions`: **226/226 PASS, 0 skipped**; `published-transactions.trx`.
- Общая Release без Browser/SqlIntegration: **5300 PASS, 11 FAIL, 1 SKIP из 5312**; `published-general.trx`. Все 11 совпадают с baseline `consumer-regression.md`: PersonLinkFormTests 8, NaturalPersonFormTests 2, PersonLinkedSectionsTests 1. Новых падений нет.
- Node TransactionsEditor: **2/2 PASS**, `published-node.log`.
- UI scan опубликованного Transactions и нового DBSelect-файла: **28 files, 0 errors, 0 review**, static-only; `published-ui-scan.log`. Рабочий общий UI + .NET: **8/8 PASS**, `r2-ui-shared-final.log`.
- Launcher validate: рабочий реестр 16 приложений и опубликованный 14 приложений, warnings=[]; `r2-launcher-validate-final.json`, `published-launcher-validate.json`.
- Transactions запущен собственным процессом PID 22376, Release, `http://localhost:5033/`. Реальная роль показывает «Только просмотр». Браузер подтверждает загрузку карточки и чистую навигацию, но dirty-сценарий не доказан: `r2-browser-navigation-final.json` содержит readOnly=true, пустое значение и отсутствие диалогов.

D09/D10 остаются безопасно заблокированными. Issue #175 остаётся открытой для повторной независимой приёмки Codex.
