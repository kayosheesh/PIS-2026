# Лабораторная работа №8. Microservices

## Цель

Разбить Mini-LMS на bounded contexts, показать асинхронную коммуникацию через Event Bus, API Gateway и базовую отказоустойчивость через Circuit Breaker.

## Адаптация задания под вариант

В примере задания используются `Request Service` и `Group Service`. Для Mini-LMS они адаптированы к реальным bounded contexts проекта:
- `Submission Service` отвечает за отправку и оценивание решений;
- `Assignment Service` владеет заданиями и их публикацией;
- `Notification Service` принимает интеграционные события и формирует уведомления.

## Реализованные сервисы

### Submission Service

- отдельная модель `SubmissionRecord`;
- свой store, не разделяемый с другими сервисами;
- REST API:
  - `POST /submissions`
  - `POST /submissions/{id}/grade`
  - `GET /submissions/{id}`
- публикация событий `SubmissionSubmitted` и `SubmissionGraded`.

### Assignment Service

- собственный bounded context для заданий;
- отдельный store и REST API:
  - `GET /assignments`
  - `POST /assignments`
  - `GET /assignments/{id}`.

### Notification Service

- отдельное хранилище уведомлений;
- подписка на события из event bus;
- хранение сообщений для студента после отправки и оценки решения.

## Event Bus

Для локальной проверки используется `InMemoryEventBus`, а для docker-оркестрации добавлена конфигурация RabbitMQ и publisher stub в `microservices/shared/event_bus.py`.

Событийный поток:
1. `Submission Service` создает отправку решения.
2. Публикуется `SubmissionSubmitted`.
3. `Notification Service` получает событие и сохраняет уведомление.
4. После оценки публикуется `SubmissionGraded`.
5. `Notification Service` создает второе уведомление.

## API Gateway

Добавлен `nginx.conf` с маршрутизацией:
- `/submissions/**` -> `submission-service`
- `/assignments/**` -> `assignment-service`
- `/notifications/**` -> `notification-service`

## Circuit Breaker

В `Submission Service` реализован `AssignmentGateway`, который обращается к `Assignment Service` через `CircuitBreaker`.

Если сервис заданий недоступен:
- при наличии кэша используется fallback;
- при отсутствии кэша возвращается `503 Assignment Service unavailable`.

Это предотвращает каскадный отказ внутри submission bounded context.

## Docker Compose

Добавлен `microservices/docker-compose.yml` со службами:
- `submission-service`
- `assignment-service`
- `notification-service`
- `rabbitmq`
- `api-gateway`

## Проверка

Покрыто тестами:
- доставка события из `Submission Service` в `Notification Service`;
- публикация второго уведомления после оценки;
- fallback через circuit breaker;
- возврат `503` при отсутствии кэша.

Команда проверки:

```bash
python -m pytest tests -q
```
