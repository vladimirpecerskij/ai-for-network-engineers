# AI for Network Engineers — Practical Lab Repository

[![Network Config Compliance Gate](https://github.comai-for-network-engineers/actions/workflows/network-compliance.yml/badge.svg)](https://github.comai-for-network-engineers/actions/workflows/network-compliance.yml)

Полный набор практических заданий, паттернов безопасности и мини-проектов по книге Джозефа Бароша **«AI for Network Engineers» (2026)**, реализованный для **Cisco IOS / Junos** на базе локальной **Ollama** (`qwen2.5:0.5b`).

## Архитектурные принципы репозитория
1. **Grounding прежде всего:** модель анализирует только фактические конфигурации, логи и выводы `show`.
2. **Deterministic Gate:** математика подсетей (`ipaddress`), парсинг CLI (`ntc-templates`), проверка строгих правил безопасности и `allow-list` выполняются детерминированным Python-кодом.
3. **Perimeter Privacy:** чувствительные конфигурации обрабатываются локально через Ollama или проходят автоматическую очистку секретов и псевдонимизацию (`ConfigRedactor`).

## Структура по главам

### Часть I. Основы и инфраструктура
- `llm.py` — универсальный клиент для локальной Ollama с поддержкой `temperature=0`, `repeat_penalty`, JSON Schema и истории диалога (**Глава 3**).
- `chapter_01/explain_error.py` — разбор ошибок и syslog на read path (**Глава 1**).
- `chapter_02/count_tokens.py`, `grounded_vs_not.py` — локальный подсчёт токенов и защита от галлюцинаций (**Глава 2**).
- `chapter_04/extract_json.py`, `few_shot_config.py`, `delimited_prompt.py` — Pydantic JSON Schema, few-shot шаблоны и защита от Prompt Injection через XML-теги (**Глава 4**).

### Часть II. Основные сетевые Use Cases
- `chapter_05/hybrid_jinja.py`, `validate_config.py`, `safe_apply_helpers.py` — гибридная генерация конфигураций (AI + Jinja2), аудит стандартов и подготовка `ROLLBACK` / `VERIFY` (**Глава 5**).
- `chapter_06/prefilter_dedupe.py`, `triage.py`, `root_cause.py` — фильтрация syslog, схлопывание дублей, NOC triage и корреляция сбоев по timestamps (**Глава 6**).
- `chapter_07/guided_troubleshooter.py`, `allowlist_copilot.py` — пошаговый co-pilot с историей и жёстким read-only allow-list (**Глава 7**).
- `chapter_08/as_built.py`, `lldp_to_mermaid.py`, `weekly_report.py` — генерация as-built документации, схем топологии Mermaid и KPI-отчётов (**Глава 8**).
- `chapter_09/ip_review.py`, `failure_review.py`, `security_review.py` — поиск пересечений подсетей (`ipaddress`), анализ SPOF и проверка hardening baseline (**Глава 9**).

### Часть III. Production-разработка, RAG и MCP Agents
- `chapter_10/robust_call.py`, `stream_and_cost.py`, `structured_retry.py` — exponential backoff с jitter, streaming, учёт токенов и retry при ошибках валидации (**Глава 10**).
- `chapter_11/parse_and_normalise.py`, `parse_then_reason.py`, `drift_explain.py` — парсинг через `ntc-templates`, мультивендорная нормализация и поиск cabling drift (**Глава 11**).
- `chapter_12/chunker.py`, `ask_network.py` — локальный гибридный RAG (stanza chunking + BM25) со ссылками на источники (**Глава 12**).
- `chapter_13/bounded_agent.py` — агент в цикле `Think -> Act -> Observe` с лимитом шагов, audit log и approval gate (**Глава 13**).
- `chapter_14/netops_server.py`, `mcp_client.py` — собственный read-only MCP-сервер и клиент на базе MCP Python SDK v2 (**Глава 14**).

### Часть IV. Модели, безопасность и эксплуатация
- `chapter_16/model_tiering.py` — калькулятор RAM/VRAM для 4-bit моделей и маршрутизация запросов по классам данных (**Глава 16**).
- `chapter_17/redact_config.py` — автоматическое вырезание секретов и обратимая псевдонимизация IP/хостов (**Глава 17**).

### Часть V. Законченные практические проекты
- `chapter_18/triage_bot.py` — Production Syslog Triage Bot с дедупликацией состояния (`bot_state.json`) и TTL (**Глава 18**).
- `chapter_19/compliance_checker.py` — параллельный аудит парка конфигураций с детерминированным CI/CD exit code (**Глава 19**).
- `chapter_20/troubleshoot_cli.py` — интерактивный CLI-ассистент диагностики с audit log и allow-list (**Глава 20**).
