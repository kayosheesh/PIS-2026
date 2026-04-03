# Mini-LMS

Единый проект для лабораторных работ по варианту 3.

## Текущий этап

На `lab-09` система доведена до межсервисного gRPC-взаимодействия:
- основной монолит Mini-LMS сохраняет domain, application и infrastructure слои;
- поверх него есть `CQRS` read-side для `SubmissionView`;
- в `microservices/` выделены bounded contexts `submission`, `assignment` и `notification`;
- между сервисами добавлен gRPC-транспорт на базе Protocol Buffers.

## Основные части проекта

- `src/domain/` - доменные сущности, value objects, агрегат и события;
- `src/application/` - команды, запросы, handlers и порты;
- `src/infrastructure/` - адаптеры, ORM, DI и CQRS projection;
- `microservices/` - микросервисная версия архитектуры с event bus, gateway и circuit breaker;
- `tests/` - unit, integration, CQRS и microservices тесты.

## Что реализовано в lab-09

- `Submission Service` как отдельный bounded context с собственным store;
- `Assignment Service` с отдельным REST API и собственной моделью данных;
- `Notification Service`, который подписывается на интеграционные события;
- `InMemoryEventBus` для локальной асинхронной коммуникации и `RabbitMQConfig` для docker-сценария;
- `CircuitBreaker` и `AssignmentGateway` для защиты submission-сервиса от падения assignment-сервиса;
- `nginx` API Gateway с маршрутизацией по сервисам;
- `docker-compose.yml` для запуска сервисов, RabbitMQ и gateway;
- `.proto` контракт `AssignmentService` для межсервисного RPC;
- сервер, клиент и generated-код для gRPC;
- server-side streaming для опубликованных заданий;
- тесты на межсервисное взаимодействие, отказоустойчивость и gRPC transport.

## Центральный use-case

`Submission Service` получает данные о задании через gRPC, студент отправляет решение, система публикует событие, а `Notification Service` формирует уведомление`

## Принцип зависимостей

В монолите зависимости по-прежнему направлены внутрь:

`infrastructure -> application -> domain`

В микросервисной части каждый bounded context изолирован по данным и взаимодействует с другими только через API или события.
