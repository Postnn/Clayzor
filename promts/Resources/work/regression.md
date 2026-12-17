# Проверки Resources от 17.12.2026

Локальная рабочая копия. Команды запускаются из корня Clayzor. Данные SQL в тестах подменены. Тесты с Browser в полном прогоне исключены по запрету запуска Chrome. Сценарии Edge приведены в windows.md и card-workflows.md.

```powershell
dotnet test tests/Clayzor.Lib.Web.Controls.Tests --artifacts-path build/check-card-224658 -c Release -p:NuGetAudit=false --filter 'FullyQualifiedName!~Browser' -v:n
```

2928 из 2928 прошли, пропусков нет. Команда отключает аудит для локального прогона и не устраняет предупреждения о зависимостях. Отдельная проверка исходников не обнаружила SQL по шаблону SELECT, UPDATE, INSERT, DELETE FROM в cs и razor приложения и ссылки на Resources в проекте Controls.

## Отрицательные проверки E01

На временных копиях пяти файлов тестов. Подключены только к сборке тестов через CustomAfterMicrosoftCommonTargets. В каталоге исходников подмен нет. Команды для повторения после основной сборки

```powershell
$dest = Join-Path $env:TEMP 'ClayResourceNegative'
python -B promts/Resources/checks/negative.py $dest
$filter = 'FullyQualifiedName~.QueryPriority|FullyQualifiedName~.PersonsAndAncestors|FullyQualifiedName~.LimitBeforePaths|FullyQualifiedName~.OldWindowCannotReloadAnotherTree|FullyQualifiedName~.UnitPatchKeepsStableKeys|FullyQualifiedName~.DeleteVerifiesResult|FullyQualifiedName~.CardRenameUpdatesTree|FullyQualifiedName~.PersonalAndBatchScalesAreIndependent|FullyQualifiedName~.RightsOnlyDoNotUpdateCard|FullyQualifiedName~.TypeChoicePersistsAndReloads|FullyQualifiedName~.RejectsConflictingRows|FullyQualifiedName~.SearchResponse'
dotnet test tests/Clayzor.Lib.Web.Controls.Tests --artifacts-path build/check-card-224658 --no-restore -c Release -p:BuildProjectReferences=false "-p:CustomAfterMicrosoftCommonTargets=$dest/negative.targets" --filter $filter -v:n
dotnet test tests/Clayzor.Lib.Web.Controls.Tests --artifacts-path build/check-card-224658 --no-restore -c Release -p:BuildProjectReferences=false --filter 'FullyQualifiedName~Resource|FullyQualifiedName~ClayTree' -v:n
```

При искажениях 15 ожидаемых отказов, 8 остальных вариантов прошли. После пересборки без подмены 285 из 285 прошли.

| Риск | Что подменено | Какая проверка сработала |
|---|---|---|
| F01 | Утрачен второй корень. В ответе SOAP count=16 вместо 12 | QueryPriority, SearchResponse для 16 |
| F02 | Включено ИЛИ вместо И. Предок помечен совпадением | PersonsAndAncestors, LimitBeforePaths |
| F03 | Запоздалое уведомление направлено новому владельцу | OldWindowCannotReloadAnotherTree |
| F04 | Два одинаковых ключа. Оставлена последняя из двух упаковок | UnitPatchKeepsStableKeys, четыре варианта RejectsConflictingRows |
| F05 | Сформирован пакет для другого лица | PersonalAndBatchScalesAreIndependent |
| F06 | Тип уже назначен до выбора | TypeChoicePersistsAndReloads |
| F07 | В реальном для модели снимке предку добавлено администрирование | RightsOnlyDoNotUpdateCard |
| F08 | Подмена перечитывания удалённой строки пустым ответом | DeleteVerifiesResult для статуса 0 и оставшегося источника |
| F10 | Срезан последний символ имени | CardRenameUpdatesTree |

Первая попытка F07 с заменой только отображаемого флага не вызвала отказа. Модель опирается на снимок связей. При изменении этого снимка тест обнаружил расхождение. F09 относится к исключённому экспорту. Подмены проверяют чувствительность утверждений, они не заменяют запуск реальных триггеров или старых клиентов.

## Повтор после исправлений редакторов
Финальный запуск команды полного набора без Browser на 17.12.2026 дал 2936 из 2936, код 0. Отдельно 293 из 293 по профилю до последней корректировки первичной загрузки. Финальная сборка проверена через Edge с обеими локалями, проверка окон завершена кодом 0. Код в Controls проверен поиском зависимостей Entities.Resources и Kesco.App.Web.Resources. Совпадений в cs и razor нет. Проверка внешних документов зависит от их стенда.

Команды из корня проекта при наличии Node, Playwright, Edge и Python

```powershell
node promts/Resources/checks/ResourceWindows.cjs --inventory
python -B promts/Resources/checks/verify.py
python -B promts/Resources/checks/release.py promts/Resources/work/review.csv
```
