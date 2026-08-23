<p align="center">
  <img src="https://img.shields.io/npm/v/autonomous-product-factory-codex-installer?style=flat-square&label=npm&color=4E9AFF" alt="npm версия">
  <img src="https://img.shields.io/npm/dm/autonomous-product-factory-codex-installer?style=flat-square&label=downloads&color=2EA043" alt="npm скачивания">
  <img src="https://img.shields.io/github/license/Astero81/ai-product-factory?style=flat-square&color=8A63D2" alt="лицензия MIT">
  <img src="https://img.shields.io/badge/node-%3E%3D20-339933?style=flat-square&logo=node.js&logoColor=white" alt="Node.js >= 20">
  <img src="https://img.shields.io/badge/Codex-ready-1F8CFF?style=flat-square&logo=openai&logoColor=white" alt="Codex ready">
  <img src="https://github.com/Astero81/ai-product-factory/actions/workflows/ci.yml/badge.svg" alt="CI">
</p>

<h1 align="center">Автономная Фабрика Продуктов для Codex</h1>

<p align="center">
  <b>Запустите полноценную AI-продуктовую организацию внутри OpenAI Codex.</b><br>
  Жизненный цикл Double Diamond · специализированные субагенты · адаптивные интервью на основе решений ·
  Design-Native UI · управляемые runtime-сервисы · релизы, подтверждённые доказательствами
</p>

<p align="center">
  <a href="README.md">English</a> · <a href="#readme">Русский</a>
</p>

---

## Что это?

**Автономная Фабрика Продуктов (APF)** — устанавливаемый скилл + 22 кастомных субагента для Codex, которые превращают одну сессию Codex в **специализированную продуктовую организацию**: продакт-менеджмент, исследования, дизайн, архитектура, разработка, QA, security-ревью и релиз — под управлением одного родительского потока с явными гейтами, проверкой на основе доказательств и ограниченными циклами выполнения.

Распространяется как интерактивный npm-инсталлятор (`apf-codex`) с мастером настройки: модели, effort рассуждений, параллельность, язык и Impeccable — всё устанавливается в ваш проект одной командой.

> **Почему не один универсальный агент?** Потому что агент, который сам исследует, решает, проектирует, пишет код, сам себя ревьюит и сам объявляет успех — это ровно та схема, где расползается скоуп, уезжают баги, а «готово» означает «я перестал над этим работать». APF разделяет автора и верификатора, машинно-проверяемые доказательства и суждения модели, `SUBMITTED` и `DONE`.

## Ключевые возможности

- **Жизненный цикл Double Diamond** — `EXECUTION MODE → ADAPTIVE INTAKE → DISCOVER → DEFINE → DEVELOP → VISUAL DIRECTION → DELIVERY PLANNING → DELIVER → RELEASE → OBSERVE`
- **Execution Mode Gate** — для каждой инициативы явно выбирается `AUTONOMOUS` или `GUIDED_FULL_INTERVIEW`; режим никогда не угадывается молча
- **Адаптивное интервью на основе решений** — вопросы по стадиям с вариантами, компромиссами, AI-рекомендациями и `AI_DECIDE`; Реестр решений с полным происхождением (`USER` / `AI_AUTONOMOUS` / `AI_DELEGATED`)
- **Формальное Delivery Planning** — WBS, Task Contracts, DAG зависимостей, критический путь и **Planning Gate**, блокирующий реализацию до валидации декомпозиции
- **Ограниченное выполнение** — маленькие опровержимые циклы, лимиты итераций, детекция застоя и классификация отказов с уровнями восстановления (L0–L7) вместо слепых повторов
- **Независимая верификация** — автор ≠ верификатор; детерминированные проверки важнее суждений модели; `PASS`/`DONE`/`RELEASED` требуют доказательств
- **Design-Native UI трек** — Impeccable участвует в создании дизайна, `$imagegen` генерирует 3 материально разных визуальных направления, Human Visual Direction Gate (`SELECT` / `REGENERATE` / `HYBRID` / `RESTART`), иммутабельные визуальные раунды
- **Runtime Service Manager** — dev-серверы как управляемые ресурсы: реестр PID/порт/health, переиспользование между субагентами, ограниченный polling готовности, восстановление орфанов; никаких бесконечных ожиданий в фоне
- **Релиз и обучение** — релизный гейт с доказательствами деплоя, цикл обучения после релиза (`OUTCOME_ACHIEVED` / `OUTCOME_MISSED` / `INSUFFICIENT_EVIDENCE`)
- **Локализация** — весь пользовательский слой на русском или английском (интервью, документация, сообщения гейтов, саммари субагентов); код и машинные идентификаторы остаются каноническими

## Быстрый старт

**Шаг 1 — установка из npm** (одноразово; даёт CLI `apf-codex`, доступный в любой директории):

```bash
npm install -g autonomous-product-factory-codex-installer
```

Требуется Node.js ≥ 20. Пакет опубликован в npm-реестре: [`autonomous-product-factory-codex-installer`](https://www.npmjs.com/package/autonomous-product-factory-codex-installer).

**Шаг 2 — запустите установщик в директории проекта:**

```bash
apf-codex install
```

Не хотите глобальной установки? Тот же мастер запускается напрямую из реестра через `npx`:

```bash
npx autonomous-product-factory-codex-installer@latest install
```

Мастер спросит:

| Параметр | По умолчанию | Комментарий |
|---|---|---|
| Язык | — | Русский или английский |
| Reasoning-модель | `gpt-5.6-sol` | оркестратор/сложная работа |
| Worker-модель | `gpt-5.6-terra` | рабочая лошадка выполнения |
| Effort (reasoning / worker) | `high` / `medium` | `minimal`–`xhigh` |
| Макс. параллельных субагентов | `8` | Codex `max_concurrent_threads_per_session` |
| Impeccable | да | дизайн/UI-инструментарий, ставится как скилл проекта |

Перезапустите Codex, если он запущен, откройте `/hooks` и одобрите проектный хук Impeccable, затем запустите фабрику:

```text
Use $autonomous-product-factory.

Goal: Build [product/feature].

Run the full lifecycle autonomously.
Use specialized subagents.
Do not implement before Planning Gate PASS.
For material UI, use Impeccable during DEVELOP before frontend implementation.
```

Или минуя мастер — флагами:

```bash
apf-codex install \
  --lang=ru --reasoning-model=gpt-5.6-sol --worker-model=gpt-5.6-terra \
  --reasoning-effort=high --worker-effort=medium --threads=8 --skip-impeccable
```

## Команды CLI

| Команда | Описание |
|---|---|
| `apf-codex install` | Интерактивный мастер установки (по умолчанию); `--from=<settings.json>` повторяет установку без вопросов из сохранённых настроек (удобно для CI) |
| `apf-codex configure` | Повторный мастер с обновлением файлов/моделей/языка |
| `apf-codex update` | Обновление скилла и субагентов с сохранением настроек |
| `apf-codex doctor` | Диагностика установки; JSON-отчёт с расхождениями (drift) относительно бандла, ненулевой код при ошибках |
| `apf-codex status` | JSON-сводка: версии, настройки, счётчики расхождений |
| `apf-codex uninstall` | Удаление управляемых артефактов APF; пользовательский контент сохраняется (`--remove-impeccable` удаляет и Impeccable) |

Локальная установка из исходников:

```bash
npm exec --yes --package=./autonomous-product-factory-codex-installer-2.8.0.tgz -- apf-codex install
```

## Что устанавливается

```text
.agents/skills/autonomous-product-factory/   # SKILL.md + 44 референса + 27 детерминированных скриптов
.codex/agents/                              # 22 специализированных субагента (модели инжектятся)
.codex/config.toml                          # включение агентов, параллельность (бэкап, если был)
AGENTS.md                                   # управляемый блок настроек APF (ваш контент сохраняется)
.product-factory/settings.json              # сохранённая конфигурация мастера (update/doctor)
.product-factory/LANGUAGE.md                # политика выбранного языка
.agents/skills/impeccable/                  # опционально, ставится через npm
```

## Как это работает

```text
                     ┌─────────────────────────────────────────────────────────┐
                     │                    EXECUTION MODE GATE                  │
                     │        AUTONOMOUS  |  GUIDED_FULL_INTERVIEW             │
                     └───────────────────────────┬─────────────────────────────┘
                                                 ▼
        ┌──────────────┐     ┌──────────────┐     ┌──────────────┐
        │   DISCOVER   │────▶│    DEFINE    │────▶│   DEVELOP    │
        │ проверка     │gate │ фиксация     │gate │ дивергенция  │
        │  проблемы    │     │  контракта   │     │ в решениях   │
        └──────────────┘     └──────────────┘     └──────┬───────┘
                                                         │ gate
        ┌──────────────┐     ┌──────────────┐     ┌──────▼───────┐
        │    RELEASE   │────▶│    DELIVER   │────▶│   DELIVERY   │
        │ деплой +     │gate │ ограниченное │gate │   PLANNING   │
        │  проверка    │     │  выполнение  │     │ WBS + DAG    │
        └──────┬───────┘     └──────────────┘     └──────────────┘
               ▼
        ┌──────────────┐
        │   OBSERVE    │   Цикл обучения продукта — релиз ещё не доказательство эффекта
        └──────────────┘
```

Ключевые механики:

- **Гейты требуют доказательств** — `PASS`, `DONE`, `RELEASED` и «исправлено» подтверждаются машинно-проверяемыми фактами (`SUBMITTED != DONE`).
- **Planning Gate блокирует код** — оркестратор не может просто выдать список задач и начать писать.
- **Ограниченные циклы** — макс. 6 итераций выполнения, макс. 2 подряд без прогресса, 1 повтор на сигнатуру отказа; при застое `recovery_specialist` перепланирует, переназначает или откатывается.
- **Изменения решений распространяются** — измените одно решение (например, `Q-AUTH-004: Google OAuth: YES → NO`) — инвалидируются и перезапускаются только затронутые артефакты/гейты/задачи.
- **Сервисы переиспользуются, а не дублируются** — фронтенд/QA/UI-агенты используют один зарегистрированный dev-сервер вместо `:3101`, `:3102`, …

## Структура репозитория

```text
bin/                 # точки входа CLI (apf-codex)
lib/                 # движок инсталлятора, i18n, TOML-редактирование, промпты
bundle/              # что устанавливается в целевой проект
  .agents/skills/autonomous-product-factory/
    SKILL.md         # плейбук фабрики
    references/      # 44 политик-документов
    scripts/         # 27 детерминированных помощников валидации
    assets/          # шаблоны гейтов/задач/решений
    schemas/         # JSON-схемы контрактов
  .codex/agents/     # 22 определения субагентов
  evals/             # сценарии оценки
models.json          # рекомендованные модели для мастера
role-groups.json     # маппинг ролей: reasoning vs worker
```

## Требования

- **Node.js ≥ 20** (только для CLI; установленный скилл не привязан к модели)
- **npm** — установщик распространяется через npm-реестр (`npm install -g autonomous-product-factory-codex-installer`)
- **OpenAI Codex** с поддержкой кастомных агентов
- Python 3.9+ для детерминированных скриптов валидации (в комплекте, вызываются агентами)
- Опционально: Impeccable (устанавливается автоматически, если не `--skip-impeccable`)

## Документация

Вся документация политик живёт внутри скилла и подгружается оркестратором по мере необходимости:

| Область | Референсы |
|---|---|
| Жизненный цикл и гейты | `state-machine.md`, `gates.md`, `planning-gate.md`, `verification-policy.md` |
| Выполнение | `execution-loop.md`, `iteration-policy.md`, `progress-model.md`, `failure-recovery.md`, `priority-model.md` |
| Решения и интервью | `adaptive-interview-engine.md`, `decision-register.md`, `decision-coverage.md`, `decision-dependency-graph.md`, `interview-gate.md` |
| UI и дизайн | `design-native-ui-lifecycle.md`, `visual-direction-workflow.md`, `visual-direction-gate.md`, `ui-design-contract.md`, `ui-quality-gate.md`, `impeccable-integration.md` |
| Runtime | `runtime-service-management.md`, `runtime-registry.md`, `runtime-timeouts.md`, `runtime-cleanup-recovery.md` |
| Релиз и обучение | `release-policy.md`, `product-learning-loop.md` |
| Роли | `roles.md`, `role-loops.md` |

## История изменений

См. [CHANGELOG.md](CHANGELOG.md).

## Участие в разработке

См. [CONTRIBUTING.md](CONTRIBUTING.md). Все изменения скилла/агентов должны проходить `bundle/.agents/skills/autonomous-product-factory/scripts/validate_bundle.py`.

## Лицензия

[MIT](LICENSE) © 2026 Astero81

## Безопасность

Нашли уязвимость? См. [SECURITY.md](SECURITY.md) — пожалуйста, **не** открывайте публичный issue.
