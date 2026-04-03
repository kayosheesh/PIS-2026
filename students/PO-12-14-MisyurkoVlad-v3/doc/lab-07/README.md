# Лабораторная работа №7. CQRS и Read Models

## Цель

Разделить write model и read model в Mini-LMS, чтобы запись оставалась в агрегате `Submission`, а чтение выполнялось из денормализованной проекции `SubmissionView`.

## Вариант

- Вариант №3
- Система: Mini-LMS
- Основной сценарий: студент отправляет решение задания на проверку

## Что сделано

### 1. Write Model

Write-side остался в агрегате `Submission` и SQL-таблице `submissions`. Он отвечает за инварианты, смену статусов и генерацию доменных событий:
- `SubmissionCreatedEvent`
- `SubmissionSubmittedEvent`
- `SubmissionFileReplacedEvent`
- `SubmissionGradedEvent`

### 2. Read Model

Для query-side добавлена отдельная денормализованная таблица `submission_views` со следующими полями:
- `submission_id`
- `assignment_id`
- `assignment_title`
- `course_id`
- `student_id`
- `status`
- `file_name`
- `storage_path`
- `created_at`
- `submitted_at`
- `grade`

Эта модель оптимизирована для чтения и не требует повторной сборки данных из `submissions` и `assignments` при каждом запросе.

### 3. Event-Driven Synchronization

Синхронизация read model выполняется через projection handler:
- команда изменяет write model;
- агрегат публикует доменное событие;
- `CompositeEventPublisher` передает событие в логирующий publisher и в projection publisher;
- projection перестраивает `SubmissionView` по данным из write model и сохраняет его в read repository.

Таким образом, query handlers больше не читают агрегаты напрямую.

### 4. Оптимизация запросов

Для `submission_views` добавлены индексы:
- по `submission_id`;
- составной индекс по `student_id, created_at`;
- составной индекс по `status, submitted_at`.

SQL-скрипт с индексами и примером `EXPLAIN` лежит в `src/infrastructure/sql/submission_read_model_optimization.sql`.

## Проверка

Покрыты:
- query handlers для чтения из read repository;
- projection в in-memory режиме;
- API-интеграция с проверкой, что после команды чтение идет из `SubmissionView`;
- обновление read model после выставления оценки.

Команда проверки:

```bash
python -m pytest tests -q
```

Результат: `32 passed`.

## Критерии

| Критерий | Выполнено |
|---|---|
| Write Model | ✅ |
| Read Model | ✅ |
| Event-Driven Sync | ✅ |
| Оптимизация запросов | ✅ |
| Тесты проекций | ✅ |
| Документация | ✅ |

## Вывод

В работе реализован паттерн CQRS: команды продолжают работать с агрегатом `Submission`, а запросы вынесены в отдельную денормализованную `SubmissionView`, которая синхронизируется доменными событиями.
