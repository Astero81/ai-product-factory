# Установка Autonomous Product Factory v2.6 в Codex

## Что это

Codex-версия автономной продуктовой фабрики:

`Discover → Define → Develop → Delivery Planning → Deliver → Release → Observe`

Ключевое отличие v2.6: после выбора решения появляется отдельный `work_planner`, который делает WBS, Task Contracts, DAG зависимостей, critical path, границы параллельной работы, роли и verification topology. Кодирование начинается только после `PLANNING GATE = PASS`.

Impeccable участвует в новой UI-разработке уже на DEVELOP.

## Windows

Распакуйте bundle. Из PowerShell:

```powershell
cd "ПУТЬ\К\BUNDLE"
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\install-codex.ps1 -Target "D:\Projects\YOUR-PROJECT"
```

Если bundle распакован прямо в целевой проект, можно указать тот же путь как Target — installer поддерживает in-place установку.

## Если Node/npm отсутствует

Можно установить Product Factory без Impeccable:

```powershell
.\install-codex.ps1 -Target "D:\Projects\YOUR-PROJECT" -SkipImpeccable
```

После установки Impeccable отдельно:

```powershell
$env:npm_config_registry = "https://registry.npmjs.org/"
npm exec --yes --package=impeccable@latest -- impeccable install --providers=codex --scope=project
```

## Impeccable

Installer использует официальный npm package `impeccable@latest`, принудительно через публичный npm registry, и устанавливает provider `codex` project-local.

После установки или обновления Impeccable **обязательно** откройте Codex и выполните:

```text
/hooks
```

Одобрите Impeccable project hook.

## Проверка

Из корня целевого проекта:

```powershell
python .agents\skills\autonomous-product-factory\scripts\validate_bundle.py .
python .agents\skills\autonomous-product-factory\scripts\check_impeccable.py .
```

Ожидается:

```text
VALID CODEX BUNDLE
IMPECCABLE INTEGRATION READY
```

## Запуск

Запустите Codex в проекте как обычно.

Skill можно выбрать через:

```text
/skills
```

или упомянуть:

```text
$autonomous-product-factory
```

Пример первого запроса:

```text
Use $autonomous-product-factory.

Goal:
Создать [продукт].

Run the full lifecycle autonomously.

Use specialized subagents.
Use work_planner after the Develop Gate.
Build Task Contracts and a dependency DAG.
Do not start implementation before Planning Gate PASS.

For material UI:
use Impeccable during design creation in DEVELOP,
freeze a Design Direction Contract,
then decompose and implement.

Use bounded progress-aware loops.
Do not blindly retry.
Use independent verification before DONE.
Backtrack when evidence invalidates the current assumption.
```

## Конфигурация subagents

Если `.codex/config.toml` отсутствует, installer создаст:

```toml
[agents]
enabled = true
max_concurrent_threads_per_session = 8
```

Если config уже существует, installer его не перезаписывает. При необходимости вручную добавьте эти ключи.

Ролевые агенты лежат в:

```text
.codex/agents/*.toml
```

Для сложных ролей используются `gpt-5.6`, для read-heavy/verification ролей — `gpt-5.6-terra`.

## Важное

`SUBMITTED != DONE`.

Work Planner не должен сам одобрять свою декомпозицию: Planning Gate независимо проверяет `product_critic`.

Для material UI:
- Product Designer создаёт/выбирает направление;
- Design System Agent формализует минимальную систему;
- Frontend Engineer реализует;
- QA проверяет функцию;
- UI Quality Reviewer независимо проверяет дизайн/адаптив/accessibility/Impeccable evidence.


# ImageGen для визуального выбора

Codex должен видеть встроенный skill `$imagegen` для генерации Style Guide/UI Kit/UI mockup boards.

Проверьте в Codex:

```text
/skills
```

или явно вызовите:

```text
$imagegen
```

Product Factory не устанавливает копию ImageGen поверх системного skill Codex. Он использует доступную Codex capability.

Если встроенная генерация изображений недоступна, Product Factory обязан остановить визуальный этап и спросить пользователя, а не самостоятельно переходить на API/CLI fallback.


# Первый запуск v2.6

После вызова `$autonomous-product-factory` для новой Initiative/Feature Product Factory должен сначала спросить режим:

```text
1. Полностью автономный
2. Полный управляемый опрос
```

В режиме 2 пользователь может отвечать коротко, например:

```text
1B 2A 3E 4C
```

где `E` может означать `AI_DECIDE`, если именно так показано в вопросе.

Состояние решений хранится в:

```text
.product-factory/decisions/
  decision-register.json
  decision-graph.json
```

Для Guided режима не удаляйте эти файлы между сессиями: они позволяют Codex продолжать опрос с того места, где он остановился.


# Runtime Service Manager v2.6

Дополнительной установки не требуется: runtime manager — обычный Python helper внутри Product Factory skill.

Пример запуска Next.js dev server агентом:

```powershell
python .agents\skills\autonomous-product-factory\scripts\runtime_service.py start `
  --id frontend-dev `
  --cwd "D:\Projects\MY-PROJECT\app" `
  --command-json '["npx.cmd","next","dev","-p","3100"]' `
  --port 3100 `
  --url "http://127.0.0.1:3100/" `
  --health-url "http://127.0.0.1:3100/" `
  --owner-task TASK-UI-001 `
  --owner-role frontend_engineer
```

Скрипт не ждёт завершения Next.js. Он ждёт только readiness (по умолчанию до 60 секунд), регистрирует PID/порт/логи и возвращает управление после `READY`.

Проверка:

```powershell
python .agents\skills\autonomous-product-factory\scripts\runtime_service.py status --id frontend-dev
```

Список:

```powershell
python .agents\skills\autonomous-product-factory\scripts\runtime_service.py list
```

Остановка после удаления consumers:

```powershell
python .agents\skills\autonomous-product-factory\scripts\runtime_service.py stop --id frontend-dev
```
