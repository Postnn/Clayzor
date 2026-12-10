# 34 из 45 (F34) — динамический грид Inventory

[Построчная сверка](F34_NTF_MATRIX.md).

Построчно сверены загрузка определения, пустая выборка, получение и сортировка колонок, фильтры, сервисные действия и подтверждение удаления. Сбой чтения не изображается пустым результатом. Диагностика SQL раскрывается отдельно. Недействительная колонка не запускает SQL. Удаление подтверждается как в legacy, отказ и SQL-сбой не повторяют команду. Схема БД не менялась.

35 профильных тестов и 2317 тестов общего набора прошли, один браузерный тест пропущен. Браузер и живая БД не запускались.

Внутренние диалоги фильтров и параметры печати/Excel сверяются отдельно в D09/D10.

| Репозиторий | Коммит ветки | Merge |
|---|---|---|
| Postnn/Clayzor.Lib.Entities | `7940f0d804cbfbfa0cc91c5db0d962f2d143864b` | [PR #20](https://github.com/Postnn/Clayzor.Lib.Entities/pull/20), `f7465181a3c87fdf6c42ba879fdd900cda31ef18` |
| Postnn/Clayzor.Lib.Web.Controls | `f00134fafe4ec795aadea8aae52bfea9d587080a` | [PR #3](https://github.com/Postnn/Clayzor.Lib.Web.Controls/pull/3), `ac5a0553dca74a946b323044e45705c2667961cb` |
| Postnn/Kesco.App.Web.Inventory | `132ae0dc8cc2b898f4120bab912cb581ec0cd2c7` | [PR #38](https://github.com/Postnn/Kesco.App.Web.Inventory/pull/38), `7fe27dd428a8985cabb7434388f67813149d1c83` |
| Postnn/Clayzor.Lib.Web.Controls.Tests | `28f04926884555c81cdc0d6f69450c70241cd922` | [PR #36](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/pull/36), `0b00b68cb8b9936ee8a2280c0595c7c03b15126a` |
