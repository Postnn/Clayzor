# 40 из 45 (D05) — ClaySelect и внешние справочники

[Построчная сверка и реестр 60 мест](D05_NTF_MATRIX.md).

Построчно сверены ClaySelect и внешние справочники, 60 мест прямой разметки (56 производственных). Ошибка поиска больше не выводится дважды и не оставляет выбираемые скрытые строки. SQL-отказ отличается от пустого результата в 20 источниках. Повтор восстановления подписи не меняет ID. Внешний возврат не принимает непроверенный или поздний ресурс, номер, оборудование или территорию. Схема БД неизменна.

159 профильных тестов и финальный общий прогон. Финальный повтор — 2355 успешных, один пропуск. Первый полный прогон выявил две гонки в тестах Maintenance и переинициализации грида; проверки синхронизированы с рендером без изменения ожидаемых результатов. Браузер и живая БД не запускались.

| Репозиторий | Коммит ветки | Merge |
|---|---|---|
| Postnn/Clayzor.Lib.DALC | `70ff03fb4569a7729e3354bdf38171e846103e9a` | [PR #1](https://github.com/Postnn/Clayzor.Lib.DALC/pull/1), `a502faf648bbbc0e61c6592c5c02af71f9af03e7` |
| Postnn/Clayzor.Lib.Web.DBSelect | `e0e182472e735b8b4e3f57565f32584786f7560e` | [PR #4](https://github.com/Postnn/Clayzor.Lib.Web.DBSelect/pull/4), `d199f50c074c591bde246bcfa7c93844b24b11a9` |
| Postnn/Clayzor.Lib.Web.Controls | `fa152a0e58ab6a3cfe3eab1996fb7dedd92b42e7` | [PR #7](https://github.com/Postnn/Clayzor.Lib.Web.Controls/pull/7), `7fc2bb84af767b60285582ad1b50e30fb1f43ea5` |
| Postnn/Kesco.App.Web.Inventory | `b8d7fc212b738747a9e0a4fa1f46f40b242148ea` | [PR #43](https://github.com/Postnn/Kesco.App.Web.Inventory/pull/43), `f7b388bf2bdf8d660e0efb3618948b90fc01d06f` |
| Postnn/Clayzor.Lib.Web.Controls.Tests | `41a59698c7f2c46def575d39ca646be4929c3e8c` | [PR #42](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/pull/42), `bbb882fb050c69df2b49ccfd9556e76d2f4b0b44` |
