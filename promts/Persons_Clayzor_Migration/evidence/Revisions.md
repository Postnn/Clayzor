# Зафиксированные версии

Срез на 16 декабря 2026 года. Для основных модулей сверены указатели суперпроекта. SHA определяет срез исходников, версия установленной системы требует сверки.

| Репозиторий | Коммит |
|---|---|
| KescoDev/Kesco.App.Web.Mvc.Persons | [20eb6b4fe7a410a3ae3350967151f177886db2a7](https://github.com/KescoDev/Kesco.App.Web.Mvc.Persons/tree/20eb6b4fe7a410a3ae3350967151f177886db2a7) |
| Postnn/Clayzor | [55a9d611bdb34d58e6807e2c51d70b4078fc2f2e](https://github.com/Postnn/Clayzor/tree/55a9d611bdb34d58e6807e2c51d70b4078fc2f2e) |
| Postnn/Kesco.App.Web.Users | [6cca0e4b58dd17292d88dcba459a44718e80b37e](https://github.com/Postnn/Kesco.App.Web.Users/tree/6cca0e4b58dd17292d88dcba459a44718e80b37e) |
| Postnn/Clayzor.Lib.Entities | [191bc674f863277e03e4eb9aaec689f83a65e8f3](https://github.com/Postnn/Clayzor.Lib.Entities/tree/191bc674f863277e03e4eb9aaec689f83a65e8f3) |
| Postnn/Clayzor.Lib.DALC | [786fed7a55d7fbf7d8515dac0b90c91a13ca1879](https://github.com/Postnn/Clayzor.Lib.DALC/tree/786fed7a55d7fbf7d8515dac0b90c91a13ca1879) |
| Postnn/Clayzor.Lib.Web.Controls | [dd53603936933b0f3318cac82897e62ee3dc01bc](https://github.com/Postnn/Clayzor.Lib.Web.Controls/tree/dd53603936933b0f3318cac82897e62ee3dc01bc) |
| Postnn/Clayzor.Lib.Web.DBSelect | [6bd25de3117b0712f73bf31f837019c8c366725e](https://github.com/Postnn/Clayzor.Lib.Web.DBSelect/tree/6bd25de3117b0712f73bf31f837019c8c366725e) |
| Postnn/Kesco.App.Web.Inventory | [aa6b3520be89f6af5845dc274133a6029cf4ed68](https://github.com/Postnn/Kesco.App.Web.Inventory/tree/aa6b3520be89f6af5845dc274133a6029cf4ed68) |
| Postnn/Kesco.App.Web.Resources | [9a1e29fe59d2df1e00c37eddba16a946bd9b041d](https://github.com/Postnn/Kesco.App.Web.Resources/tree/9a1e29fe59d2df1e00c37eddba16a946bd9b041d) |
| Postnn/Clayzor.Lib.Web.Controls.Tests | [d3dc6e4e046ccac204b891ec4aeb439d3e170409](https://github.com/Postnn/Clayzor.Lib.Web.Controls.Tests/tree/d3dc6e4e046ccac204b891ec4aeb439d3e170409) |

## Как читать приложения

В [реестре](Surface.md) собраны 23 контроллера Persons.Web и Persons.Controls, 36 представлений под Web/Views, включая два ascx и тестовые файлы, и 16 методов ASMX. Публичные методы посчитаны по объявлениям, без конструкторов и унаследованных методов. Для наследования добавлены отдельные пометки.

[Fields.csv](Fields.csv) содержит 707 найденных объявлений полей и автосвойств с выбранными атрибутами. Сверяй класс с путём, это статическая выборка. Правила из FluentValidation, скриптов и процедур проверяются дополнительно. [SqlReferences.csv](SqlReferences.csv) содержит 292 упоминаний по строкам в изученных файлах. Одинаковое имя в разных местах полезно для трассировки. Ни количество упоминаний, ни наличие метода не подтверждают вызов на рабочей системе.
