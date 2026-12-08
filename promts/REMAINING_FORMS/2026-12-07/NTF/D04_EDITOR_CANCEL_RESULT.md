# 39 из 45 (D04) — диалог отмены редактора

[Построчная сверка](D04_NTF_MATRIX.md).

Построчно сверены 14 точек отмены редактора. Не предлагается сброс read-only шаблона, когда обработчик не может его выполнить. В Maintenance явно показана отмена неотправленного вопроса, с разными подписями для отмены и ухода. Для новой карточки Tel подпись отражает начальное состояние, а три оставшихся окна перетаскиваются. Сохранены FORM-01 и DR-01, ручное управление черновиками не вводилось.

Профиль вызывающих форм 189/189. Общий прогон после добавления отдельных проверок выбора — 2340 успешных, один браузерный тест пропущен. Браузер и живая БД не запускались.

| Репозиторий | Коммит ветки | Merge |
|---|---|---|
| Postnn/Clayzor.Lib.Web.Controls | `840219f487dd8da0d6c1a4078d2629f227451cad` | [PR #6](https://github.com/Postnn/Clayzor.Lib.Web.Controls/pull/6), `97c85b32fd8072b4e495af49e30be31059f7f5f5` |
| Postnn/Kesco.App.Web.Inventory | `ca511684dc4354d48c8a4cb9d55629d3ec6ad367` | [PR #42](https://github.com/Postnn/Kesco.App.Web.Inventory/pull/42), `d9e5a2bf7d013397ac4bb29911247fd2a2f13970` |
| Postnn/Clayzor.Lib.Web.Controls.Tests | `f60ac13b1ad9323af649bad5adc253d204537793` | [PR #41](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/pull/41), `344b89234cebcc0458c9e75f29e0687a8c12a707` |
