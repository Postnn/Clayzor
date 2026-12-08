# 41 из 45 (D06) — ошибки и раскрытие деталей

[Построчная сверка](D06_NTF_MATRIX.md).

Сверена единая панель диагностики, места локальных ошибок, скрытие технических сведений и закрытие. SQL, параметры и стек доступны после раскрытия. Секреты скрываются. Один экземпляр ошибки не показывается одновременно локально и в общем баннере, другой сбой остаётся доступен. Действия повтора и правила сохранения не менялись.

Финальный общий прогон — 2358 успешных, один пропуск. Браузер и живая БД не запускались.

| Репозиторий | Коммит ветки | Merge |
|---|---|---|
| Postnn/Clayzor.Lib.Entities | `8cf61bc6e51ecdfe112eeb1a21657c59582f0806` | [PR #21](https://github.com/Postnn/Clayzor.Lib.Entities/pull/21), `10a9f2514ede9de109348cc792ea4173dd8906dc` |
| Postnn/Clayzor.Lib.Web.Controls | `651e060e674a7541e27c541a8d197c85707dce25` | [PR #8](https://github.com/Postnn/Clayzor.Lib.Web.Controls/pull/8), `89a0ba300387384df0a44b34a031246405292c6c` |
| Postnn/Kesco.App.Web.Inventory | `de01afd6f4a7fbd11e5bf72add867d1252b55fea` | [PR #44](https://github.com/Postnn/Kesco.App.Web.Inventory/pull/44), `43bab84fc9dd5fe5dbb6e2fb7f98227e82c3cd30` |
| Postnn/Clayzor.Lib.Web.Controls.Tests | `9c75605a49c075132821cecf389d9af99a3d946d` | [PR #43](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/pull/43), `37774c7308a2e3eb3bfbac106186622f6fca8569` |
