# P17 · Логотип и кэш изображений

Реализация на изолированном транспорте. Исходный endpoint `AssetsController.Logo` и `LogotypeAccessor.GetPersonLogotype` сверены с `PersonLogoEndpoint` и `PersonInfoData`.

- `PersonLogotype` возвращает `PersonId`, `PhotoId`, байты и `ChangedAt`; `SELECT_PersonInfoLogotype` применяет пересечение `id` и `phId`, сортирует по `ДатаСохранения DESC`. Прежний `ReadLogotypeAsync` сохранил сигнатуру и порядок проверки доступа.
- Маршруты `/PersonLogo/{id}`, `/PersonLogo`, `/Assets/Logo`, `/Assets.aspx/Logo` используют один защищённый обработчик. Отсутствие изображения, несовпадение владельца, повреждение и превышение ограничений дают `AlfNoPhoto.jpg`; SQL-ошибка возвращает 503 и не маскируется отсутствием изображения.
- `SixLabors.ImageSharp 3.1.12` декодирует и кодирует GIF. `h` имеет приоритет над `w`, пропорции и лимит пикселей проверяются. ETag включает версию, обе размерности и SHA-256 содержимого. `Cache-Control: private, no-cache`; доступ проверяется до 304.

## Проверки

`dotnet test tests/Clayzor.Lib.Web.Controls.Tests/Clayzor.Lib.Web.Controls.Tests.csproj -c Release --no-restore --filter "FullyQualifiedName~PersonLogoP17Tests|FullyQualifiedName~PersonSelectionP09Tests"` — **22 passed, 0 failed, 0 skipped**.

- P17-A: `300×400` при `w=300&h=100` даёт GIF `75×100`; `w` входит в ETag, но не меняет приоритет `h`. Совпадающий ETag даёт 304. Другая высота и другая фотография дают новый файл. При отзыве доступа — заглушка.
- P17-B: пересечение `phId=9&id=7` возвращает изображение с параметрами `PhotoId=9`, `PersonId=7`; несовпадающий `phId=8`, отказ доступа, повреждённые и отсутствующие байты не выдают чужое изображение.
- Прежний `LogotypeChecksAccessOnEveryRead` подтверждает совместимость старого API.

Реальные IIS, браузер и SQL Server не запускались по границам #162. Внешняя проверка кэша и декодирования остаётся отдельной.
