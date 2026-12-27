# P17 · Логотип и кэш изображений

Реализация на изолированном транспорте. Исходный endpoint `AssetsController.Logo` и `LogotypeAccessor.GetPersonLogotype` сверены с `PersonLogoEndpoint` и `PersonInfoData`.

- `PersonLogotype` возвращает `PersonId`, `PhotoId`, байты и `ChangedAt`; новые `SELECT_PersonLogotypeOwner` и `SELECT_PersonLogotypeEntry` проверяют владельца до чтения байтов и применяют пересечение `id`/`phId`. Прежний `SELECT_PersonInfoLogotype` и `ReadLogotypeAsync` сохранены для совместимости.
- Маршруты `/PersonLogo/{id}`, `/PersonLogo`, `/Assets/Logo`, `/Assets.aspx/Logo`, `/Assets/Logo/{id}` и `/Assets.aspx/Logo/{id}` используют один защищённый обработчик; сегмент маршрута читается через `RouteValues["id"]`. Отсутствие изображения, несовпадение владельца, повреждение и превышение ограничений дают `AlfNoPhoto.jpg`; SQL-ошибка возвращает 503 и не маскируется отсутствием изображения.
- `SixLabors.ImageSharp 3.1.12` декодирует и кодирует GIF. `h` имеет приоритет над `w`, пропорции и лимит пикселей проверяются. ETag включает версию, обе размерности и SHA-256 содержимого. `Cache-Control: private, no-cache`; доступ проверяется до 304.

## Проверки

`dotnet test tests/Clayzor.Lib.Web.Controls.Tests/Clayzor.Lib.Web.Controls.Tests.csproj -c Release --no-restore --filter "FullyQualifiedName~PersonLogoP17Tests|FullyQualifiedName~PersonSelectionP09Tests"` — **23 passed, 0 failed, 0 skipped**. Итоговый общий P17/P09/P39 — **31/31**, TRX `/tmp/clayzor-goal02/p17-p39-final.trx`.

- P17-A: `300×400` при `w=300&h=100` даёт GIF `75×100`; `w` входит в ETag, но не меняет приоритет `h`. Совпадающий ETag даёт 304. Другая высота и другая фотография дают новый файл. При отзыве доступа — заглушка.
- P17-B: пересечение `phId=9&id=7` возвращает изображение с параметрами `PhotoId=9`, `PersonId=7`; несовпадающий `phId=8`, отказ доступа, повреждённые и отсутствующие байты не выдают чужое изображение.
- Прежний `LogotypeChecksAccessOnEveryRead` подтверждает совместимость старого API.

Реальные IIS, браузер и SQL Server не запускались по границам #162. Внешняя проверка кэша и декодирования остаётся отдельной.
