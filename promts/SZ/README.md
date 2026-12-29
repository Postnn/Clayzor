# Служебные записки · Clayzor

[Уточнение для активного GOAL #172](START.md) · [Оркестратор SZ01–SZ13](00_SZ_Clayzor_Orchestrator.md) · [Промт реализации](01_Implementation.md) · [Проверка результата](06_Acceptance.md)

[Задание #172](https://github.com/Postnn/Clayzor/issues/172) уже выполняется. [Хост опубликован](https://github.com/Postnn/Kesco.App.Web.Docs.SZ/commit/a2c8591adf8149de22147714bc71787e0fa47b74). Продолжай с фактического состояния. Актуальные версии модулей, порядок сохранения прогресса и дополнения к приёмке указаны в [оркестраторе](00_SZ_Clayzor_Orchestrator.md). Исторические версии в `sources.csv` нужны для сопоставления с исходным анализом.

Самостоятельное веб-приложение на общей архитектуре ЭФ Clayzor. Деловые сценарии восстановлены по исходникам V3. Подтверждение фактических переходов, метаданных БД и разрешённых действий входит в реализацию.

| Начальная точка | Тип | Отдельный промт |
|---|---:|---|
| master.aspx | | [Выбор способа оплаты и передача черновика](prompts/master.md) |
| sz1.aspx | 2294 | [Рублёвая оплата через банк РФ](prompts/sz1.md) |
| sz2.aspx | 2327 | [Рублёвая оплата через иностранный банк](prompts/sz2.md) |
| sz3.aspx | 2295 | [Валютная оплата](prompts/sz3.md) |
| sz4.aspx | 2328 | [Налоги и ЕНП](prompts/sz4.md) |
| sz5.aspx | 2329 | [Страховые взносы](prompts/sz5.md) |
| SzPosition.aspx и SZBudgetPosition.aspx | | [Позиции НДС и бюджет](prompts/positions.md) |
| Остальные переходы | | [Дочерние экраны и возврат](prompts/related.md) |

Общие материалы — [карта вызовов](02_Routes.md), [коммерческие расчёты](03_Commercial.md), [команды и подписи](04_Lifecycle.md), [хост и Launcher](05_Launcher.md), [skill электронных форм](../../.agents/skills/clayzor-document-forms/SKILL.md).

Исходные данные — [115 ссылок на закреплённые версии](evidence/sources.csv), [87 объявлений](evidence/v3-fields.csv), [370 элементов разметки и вызовов](evidence/v3-ui.csv), [112 сценариев приёмки](evidence/cases.csv). Контроль комплекта и реестра выполняет [check.py](checks/check.py). Текущие результаты находятся в рабочем `evidence/review.csv`, дополнения — в `evidence/additional.md`.
