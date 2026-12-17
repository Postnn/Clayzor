# Справочник типов лиц · 17.12.2026

Цель старта — инициализировать Kesco.App.Web.Themes и перенести безопасную часть просмотра. Clayzor 776cc71, legacy Themes 764627f, Styles fddc5a2. Состояние до правок, версии, клиенты и ограничения собраны в [work/start.md](../Themes/work/start.md). Ветка Persons и её P07/P08, P19/P20 не изменялись. Документация предыдущего проекта находится в docs/Resources-Migration.md.

- 01/22 T01 PASS. 10 ASPX, GetCaption, SettingsHandler и Global сверены. Оба JS replay по 24 наблюдения совпали с эталонами. Живые клиенты не переключались.
- 02/22 T02 IMPLEMENTED. Clayzor.sln, src/Kesco.App.Web.Themes, ссылка на проект в тестовой сборке, PersonThemeTests.cs. Запуск Development на 5025, Negotiate, OutOfProcess, штатные ассеты Clayzor. Доступны /, /Search, /search.aspx. Параметры возврата и редактирования пока блокируются. В первом запуске был сбой обязательной схемы ClayTree. После задания SelectSql и Schema повторная проверка успешна. Контролы не изменены.
- 03/22 T03 ACTIVE. В src/Clayzor.Lib.Entities изменён SQLQueries.cs, добавлен PersonTypes/PersonTheme.cs. Employee через DS_user, чтение через DS_person. Прямые проверки пяти представлений вернули 0 видимых строк при 292 записях ТипыЛиц. Метаданные сохранены в promts/Themes/work. Нет SELECT на sys.sql_expression_dependencies в DS_person, нет подтверждённого соответствия ключей двух источников прав. Изменений БД и ролей нет.

Проверки Release — 0 ошибок, 14 предупреждений. dotnet test tests/Clayzor.Lib.Web.Controls.Tests -c Release --artifacts-path build/check-themes-5025 --filter "FullyQualifiedName~PersonThemeTests|FullyQualifiedName~ClayTree" — 115/115. Полный фильтр FullyQualifiedName!~Browser — 2950/2950. Edge, проверка виртуальной директории /Themes, F5 и ширины 320–1920. HTTP 401 без аутентификации. Последний verify.py успешен, verify.py --release ожидаемо NOT READY, 195 открытых строк по всем реестрам. На стенде нет доступной длинной подписи для T02-06. Журнал запуска содержит предупреждение об отсутствии порта HTTPS для локального HTTP.

Запущен один экземпляр localhost:5025, Release PID 1056, Development, PathBase=/Themes для проверки. Работает и корневой /Search. Проект в локальном решении, отдельный GitHub-репозиторий не найден. Без отдельного решения не публиковать, не создавать удалённый репозиторий и не менять ссылки существующих клиентов. Новых коммитов нет.

Следом сверить доступ двух сотрудников и подтвердить SQL-контракт прав для T03. Независимо от этого начать T04 со сверки имеющихся источников Persons. Вести Progress.csv, Checks.csv, Decisions.csv и Interfaces.csv в promts/Themes, использовать этот файл передачи.

## 17.12.2026. Первая публикация Themes по поручению владельца

Postnn/Kesco.App.Web.Themes — публичный сабмодуль по образцу Resources, main 31833cb, Entities be397b5, тесты 03bee67. Скрипты Publish-ClayRelease и Install-ClayRelease принимают Themes, Test-ClayIis проверяет оба маршрута и общее подключение SignalR. Установлен первый архив Themes-20261217-themes-31833cb.zip на локальный сайт Clayzor, пул ClayzorPlatform. Старых пакетов Themes нет. IIS проверен по 13 маршрутам и 66 ресурсам, 6 приложений. Проверены анонимный отказ 401 и совпадение DLL с архивом.

После настройки владельцем прав через DS_person доступны 106 тем, 7 каталогов, 292 типа. В Edge на IIS 14 корневых узлов, после F5 столько же. Проверка запроса без совпадений на 5025 не прошла, ClayTree вызывает повторное чтение корней. Исправлять в источнике Themes после фиксации этого среза. Общие компоненты не менять. Сравнение двух сотрудников и D02 остаются открыты.
