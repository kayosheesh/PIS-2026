# Architecture.md

## Submission Service в Mini-LMS

Центральный сервис второй лабораторной: `Submission Service`.

Он обслуживает основной сценарий из `lab-01`: студент отправляет решение задания на проверку.

## Архитектурная схема

```text
+------------------------------------------------------+
|                Infrastructure Layer                  |
|  SubmissionController                               |
|  InMemorySubmissionRepository                       |
|  InMemoryAssignmentRepository                       |
|  LocalFileStorage                                   |
|  LoggingNotificationService                         |
+-------------------------+----------------------------+
                          |
                          v
+------------------------------------------------------+
|                 Application Layer                    |
|  Inbound Ports:                                      |
|    - SubmitSolutionUseCase                           |
|    - GetSubmissionUseCase                            |
|  Outbound Ports:                                     |
|    - SubmissionRepository                            |
|    - AssignmentRepository                            |
|    - FileStorage                                     |
|    - NotificationService                             |
|  Service:                                            |
|    - SubmissionService                               |
+-------------------------+----------------------------+
                          |
                          v
+------------------------------------------------------+
|                    Domain Layer                      |
|  Entities / Models:                                  |
|    - Course                                           |
|    - Assignment                                       |
|    - Submission                                       |
|  Exceptions:                                          |
|    - DomainException                                  |
+------------------------------------------------------+
```

## Направление зависимостей

Зависимости направлены внутрь:

`Infrastructure -> Application -> Domain`

Это означает:

- доменный слой ничего не знает о контроллерах, БД и хранилищах;
- прикладной слой знает только интерфейсы зависимостей;
- инфраструктура реализует эти интерфейсы.

## Входные порты

### SubmitSolutionUseCase

Определяет контракт отправки решения на проверку. Это основной способ, которым внешний мир вызывает приложение.

### GetSubmissionUseCase

Определяет контракт получения сведений о сдаче по идентификатору.

## Выходные порты

### SubmissionRepository

Абстракция хранилища сдач.

### AssignmentRepository

Абстракция доступа к заданиям и их метаданным.

### FileStorage

Абстракция файлового хранилища для сохранения решений.

### NotificationService

Абстракция сервиса уведомлений преподавателя.

## Адаптеры

### Входной адаптер

`SubmissionController` принимает внешний запрос и делегирует его в `SubmitSolutionUseCase`.

### Выходные адаптеры

- `InMemorySubmissionRepository` хранит сдачи в памяти;
- `InMemoryAssignmentRepository` хранит задания в памяти;
- `LocalFileStorage` имитирует файловое хранилище;
- `LoggingNotificationService` имитирует отправку уведомлений через логирование.

## Почему это hexagonal architecture

- бизнес-логика не зависит от конкретной БД и HTTP;
- контроллер можно заменить на CLI, gRPC или GraphQL без изменения application и domain;
- in-memory реализации можно заменить на PostgreSQL, S3 и SMTP-адаптеры без изменения use-case;
- `SubmissionService` легко тестировать через моки портов.

## Связь с lab-01

В первой лабораторной был описан транзакционный сценарий отправки решения. Во второй лабораторной этот же сценарий был перенесен в архитектурный каркас:

- use-case превратился во входной порт;
- зависимости на файловое хранилище и уведомления превратились в выходные порты;
- сценарий сохранения сдачи стал центральной ответственностью `SubmissionService`.
