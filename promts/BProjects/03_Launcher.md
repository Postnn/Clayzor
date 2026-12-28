# Подключение BProjects и реестр Launcher

## Перед запуском

1. Сверь [правила Clayzor](https://github.com/Postnn/Clayzor/blob/main/docs/agents/launcher.md), AGENTS.md и README Launcher. На срезе [f36201fb](https://github.com/Postnn/Clayzor.Launcher/blob/f36201fb85f069bf316fc72264048e376b2dc9fd/launcher.json) Residences уже занимает 5027. **5028 — предварительный кандидат**, занятость на VM не проверена. Используй выданный порт, не переназначай чужие порты.
2. Целевой проект `src/Kesco.App.Web.BProjects/Kesco.App.Web.BProjects.csproj`. Убедись, что приватный origin Postnn/Kesco.App.Web.BProjects отсутствует либо соответствует заданию. 404 под одной учётной записью ещё не доказывает отсутствия приватного репозитория. Не затрагивай KescoDev. При разрешении создай недостающий репозиторий с main, опубликуй минимальный собираемый хост без секретов, оформи новый сабмодуль и решение. Проверь .gitmodules, режим 160000, удалённый SHA и доступ интеграторов. Не добавляй Launcher в решение.
3. Реализация в C:\CLAYZOR-CODEX\Clayzor. На проверенной версии единственный рабочий реестр находится в C:\CLAYZOR-KIMI\Clayzor\tools\Clayzor.Launcher\launcher.json. Перед записью проверь текущее правило и занятость файлов. В основной копии CLI сначала проверяет наличие настоящего csproj. Подключи разрешённую опубликованную версию нового модуля в свободный целевой каталог. Не переключай ветку Kimi. Не используй пустой csproj, junction, подмену project полем instanceDirs или второй реестр.
4. Из основной копии выполни команды ниже. Сначала проверь версию, контрольную сумму EXE, PID и каталоги экземпляров. Отслеживай код выхода и предупреждения.

```powershell
$launcher = '.\tools\Clayzor.Launcher\artifacts\Clayzor.Launcher.exe'
$project = 'src/Kesco.App.Web.BProjects/Kesco.App.Web.BProjects.csproj'
& $launcher status --json
& $launcher config validate --json
& $launcher config scan --json
& $launcher config next-port --json
# Только если BProjects ещё не зарегистрирован
& $launcher config register --id BProjects --title 'Справочник бизнес-проектов' --project $project --profile Development --auto-port --json
& $launcher config validate --json
& $launcher status --json
```

Команда next-port не резервирует порт. Исключи порты выключенных приложений, служебные, зарезервированные и занятые IPv4/IPv6. Сверь результат register с Properties/launchSettings.json в Development и настройками тестового запуска. Сохрани корректное назначение при повторе. Разрешено управлять только своими процессами. Для стандартного worktree основной Launcher распознаёт экземпляры. При нестандартной сборке настрой обнаружение по документации. Сверь instances[].directory, source, port и pid с проверяемой сборкой Codex.

## После первого интерактивного открытия каждой формы

Сразу добавь рабочий маршрут в основной реестр. Для поиска home=bprojects.home, readyPath=/Search.aspx. Пример итогового массива forms ниже. Это шаблон назначения, а не файл для прямой замены. Сверь маршруты и параметры с кодом. Включай только работающие пункты и дополняй по мере реализации. Отдельно продемонстрируй открытие карточки по id, создание через parentId, copyID, поиск с предвыбором и ограничением корней на разрешённых тестовых ID.

```json
[
  {
    "id": "bprojects.home",
    "title": "Справочник бизнес-проектов",
    "path": "/Search.aspx",
    "aliases": [
      "/",
      "/Search"
    ],
    "selector": "both",
    "parameters": [
      {
        "key": "clid",
        "type": "int",
        "label": "Клиент",
        "description": "Контекст настроек"
      },
      {
        "key": "id",
        "type": "int",
        "label": "Проект",
        "description": "Перейти к существующему проекту"
      },
      {
        "key": "idloc",
        "type": "int",
        "label": "Код V4",
        "description": "Запасной адрес узла"
      },
      {
        "key": "rootids",
        "type": "ids",
        "label": "Корни",
        "description": "Границы доступных поддеревьев"
      },
      {
        "key": "root",
        "type": "ids",
        "label": "Корни V4",
        "description": "Альтернативное имя rootids"
      },
      {
        "key": "parent",
        "type": "ids",
        "label": "Область V4",
        "description": "Запасное имя для корней поиска"
      },
      {
        "key": "search",
        "type": "string",
        "label": "Поиск",
        "description": "Начальный текст"
      },
      {
        "key": "return",
        "type": "string",
        "label": "Выбор",
        "description": "1 — один, 2 — несколько"
      },
      {
        "key": "returnFormat",
        "type": "string",
        "label": "Результат",
        "description": "items — коды и названия, ids — только коды"
      },
      {
        "key": "selectedids",
        "type": "ids",
        "label": "Предвыбор",
        "description": "Начальные коды проектов через запятую"
      },
      {
        "key": "selectedid",
        "type": "ids",
        "label": "Предвыбор Clayzor",
        "description": "Совместимое имя вместо selectedids"
      },
      {
        "key": "orgList",
        "type": "ids",
        "label": "Организации",
        "description": "Ограничение по доступным организациям"
      }
    ],
    "presets": [
      {
        "id": "browse",
        "title": "Просмотр",
        "values": {}
      },
      {
        "id": "one",
        "title": "Один проект",
        "values": {
          "return": "1",
          "returnFormat": "items"
        }
      },
      {
        "id": "many",
        "title": "Несколько проектов",
        "values": {
          "return": "2",
          "returnFormat": "items"
        }
      },
      {
        "id": "codes",
        "title": "Массив кодов ClaySelect",
        "values": {
          "return": "2",
          "returnFormat": "ids"
        }
      }
    ]
  },
  {
    "id": "bprojects.card",
    "title": "Карточка бизнес-проекта",
    "path": "/BProject.aspx",
    "aliases": [
      "/BProject"
    ],
    "parameters": [
      {
        "key": "clid",
        "type": "int",
        "label": "Клиент",
        "description": "Контекст настроек"
      },
      {
        "key": "id",
        "type": "int",
        "label": "Проект",
        "description": "Перейти к существующему проекту"
      },
      {
        "key": "rootids",
        "type": "ids",
        "label": "Корни",
        "description": "Границы доступных поддеревьев"
      },
      {
        "key": "orgList",
        "type": "ids",
        "label": "Организации",
        "description": "Ограничение по доступным организациям"
      },
      {
        "key": "new",
        "type": "string",
        "label": "Создание",
        "description": "1 — новый верхний проект"
      },
      {
        "key": "parentId",
        "type": "int",
        "label": "Родитель",
        "description": "Создать дочерний проект"
      },
      {
        "key": "copyID",
        "type": "int",
        "label": "Копия",
        "description": "Открыть копию проекта"
      },
      {
        "key": "text",
        "type": "string",
        "label": "Название",
        "description": "Начальное название при создании"
      }
    ],
    "presets": [
      {
        "id": "new",
        "title": "Новый проект",
        "values": {
          "new": "1"
        }
      }
    ]
  }
]
```

- Не зашивай реальные идентификаторы владельцев, callbackUrl, requestId, returnOrigin, returnAck, cookie, токены и пароли. Параметры адресного вызова формируются на сеанс. В формах вызова сверь uriBindings с реальными настройками URI_bproject_search, URI_bproject_form и URI_bproject_srv. Не меняй боевые адреса.
- Обновляй только целевые записи. Проверь конфликт версий, UTF-8, атомарную замену, уникальность ID и портов, загрузку без перезапуска, `config validate --json`, `config scan --json`, `status --json`, `open bprojects.home --url-only`, `open bprojects.card --param new=1 --url-only` и открытие обеих форм из интерфейса с выбором нужного порта. Проверь реальную отправку 1 и 2 через эмулятор и реальное применение в прикладном получателе. Не выдавай URL-only за браузерное испытание.
- При изменении только JSON не пересобирай EXE. Сначала обеспечь доступность коммита Launcher в целевом main, затем обнови ссылку в суперпроекте. Не захватывай изменения #169 или Kimi. Если регистрация фактически заблокирована, зафиксируй причину и продолжай независимые тесты без запуска незарегистрированного хоста.
