# Лабораторная работа №9. Protocol Buffers и gRPC

## Цель

Заменить REST-вызовы между микросервисами на gRPC и Protocol Buffers, а также показать unary RPC, server-side streaming и автоматическую генерацию кода из `.proto`.

## Адаптация под Mini-LMS

В `lab-08` взаимодействие между bounded contexts шло через REST и event bus. В `lab-09` для межсервисного запроса между `Submission Service` и `Assignment Service` добавлен gRPC-транспорт.

## Что реализовано

### 1. Protocol Buffers

Добавлен контракт:
- `microservices/grpc/proto/assignment_service.proto`

В нем описаны:
- сервис `AssignmentService`;
- unary методы `GetAssignment` и `ListAssignments`;
- server-side streaming метод `StreamPublishedAssignments`;
- сообщения `Assignment`, `GetAssignmentRequest`, `GetAssignmentResponse`, `ListAssignmentsResponse`.

### 2. Генерация кода

Добавлен генератор:
- `microservices/grpc/generate_protos.py`

Он запускает `grpc_tools.protoc` и генерирует Python-модули в `microservices/grpc/generated/`.

### 3. gRPC Server

Реализован сервер:
- `microservices/grpc/server.py`

Сервер поднимает `AssignmentServiceGrpc` и работает поверх bounded context `Assignment Service`.

### 4. gRPC Client

Реализован клиент:
- `microservices/grpc/client.py`

Клиент вызывает unary RPC и читает server stream. Дополнительно добавлен адаптер:
- `microservices/submission_service/grpc_assignment_client.py`

Он показывает, как `Submission Service` может заменить REST lookup на gRPC-вызов.

### 5. Streaming

Метод `StreamPublishedAssignments` возвращает только опубликованные задания и демонстрирует server-side streaming для real-time/continuous reading сценариев.

## Проверка

Тестами покрыто:
- unary RPC `GetAssignment`;
- unary RPC `ListAssignments`;
- server-side streaming `StreamPublishedAssignments`.

Команда проверки:

```bash
python -m pytest tests -q
```

## Вывод

В работе реализован gRPC-транспорт для Mini-LMS: контракт описан в `.proto`, код генерируется через `protoc`, сервер и клиент работают на реальном `grpcio`, а `Submission Service` получил готовый адаптер для перехода с REST на gRPC.
