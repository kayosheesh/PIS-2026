# Лабораторная работа №5

## По дисциплине

`Проектирование интернет-систем`

## Тема

`Infrastructure Layer: Repository, REST API, БД`

## Вариант №3. Мини-LMS «Учись, не болей»

**Ядро домена:** курсы, задания, студенты, сдачи решений, оценивание.

## Цель работы

Реализовать инфраструктурный слой для Mini-LMS: адаптеры repository для SQLAlchemy, входящий REST API на FastAPI, конфигурацию БД и инфраструктурные артефакты для локального запуска.

## Repository

В инфраструктурном слое реализованы SQLAlchemy-адаптеры:

1. `SqlAlchemyAssignmentRepository`
   Загружает задания из таблицы `assignments` и восстанавливает domain entity `Assignment`.
2. `SqlAlchemySubmissionRepository`
   Сохраняет и загружает агрегат `Submission`, а также поддерживает выборку по студенту через `find_by_student_id(...)`.

Для persistence используются ORM-модели:

- `AssignmentOrm`
- `SubmissionOrm`

Они расположены в `src/infrastructure/orm/models.py`.

## REST API

Входящий адаптер `src/infrastructure/adapter/inbound/submission_controller.py` реализует FastAPI router со следующими endpoint-ами:

| Метод | Path | Назначение |
|------|------|------------|
| `GET` | `/api/health` | health check |
| `POST` | `/api/submissions` | отправить решение |
| `POST` | `/api/submissions/{submission_id}/replace-file` | заменить файл сдачи |
| `POST` | `/api/submissions/{submission_id}/grade` | выставить оценку |
| `GET` | `/api/submissions/{submission_id}` | получить одну сдачу |
| `GET` | `/api/students/{student_id}/submissions` | получить сдачи студента |

REST-контроллер не работает напрямую с доменом, а преобразует HTTP payload в command/query DTO и делегирует вызовы в application facade `SubmissionService`.

## База данных и конфигурация

Файл `src/infrastructure/config/database.py` настраивает:

- `DATABASE_URL`;
- SQLAlchemy `engine`;
- `SessionLocal`;
- dependency `get_db_session()`.

По умолчанию приложение использует SQLite (`sqlite:///./mini_lms.db`) для локального запуска и тестов. Для Docker/Production-сценария предусмотрен PostgreSQL URL.

Файл `src/infrastructure/config/dependency_injection.py`:

- инициализирует схему БД;
- сидирует базовое задание `assignment-001`;
- собирает SQLAlchemy repository и application service;
- поддерживает режимы `db` и `memory`.

## Docker Compose и миграции

В `src/mini-lms/docker-compose.yml` добавлены сервисы:

- `db` — PostgreSQL 16;
- `app` — запуск FastAPI приложения;

Также добавлены инфраструктурные артефакты:

- `alembic.ini`;
- SQL-шаблон миграции `alembic/versions/20260330_0001_create_submission_tables.sql`.

## Event Publisher

Инфраструктурный адаптер `LoggingEventPublisher` реализует порт `EventPublisher` и публикует доменные события в лог. Это простой вариант исходящего адаптера, который можно позже заменить на RabbitMQ или Kafka.

## Интеграционные тесты

Интеграционные тесты находятся в `tests/test_integration.py` и проверяют:

1. HTTP `POST /api/submissions` + последующий `GET /api/submissions/{id}`;
2. HTTP `GET /api/students/{student_id}/submissions`.

Тесты запускаются через `FastAPI TestClient` и SQLite-файл, созданный внутри проекта. Это позволяет проверять инфраструктурный слой без поднятия внешнего Docker-окружения.

## Результат проверки

Локально успешно выполнено:

```bash
python -m pytest tests -q
```

Результат: `28 passed`

## Таблица критериев

| Критерий | Выполнено |
|----------|-----------|
| Repository: интерфейс + ORM | ✅ |
| REST Controller | ✅ |
| БД: конфигурация + docker-compose | ✅ |
| Event Publisher | ✅ |
| Интеграционные тесты | ✅ |
| Документация | ✅ |

## Контрольные вопросы

1. **Почему Repository находится в Infrastructure, а не в Domain?**  
   Потому что он зависит от технических деталей хранения данных: ORM, SQL, соединения с БД. Domain layer должен знать только порт, а не способ хранения.

2. **В чем преимущество ORM над обычным SQL?**  
   ORM упрощает маппинг между объектной моделью и таблицами, централизует схему и снижает объем ручного SQL-кода в типовых операциях.

3. **Зачем использовать миграции вместо ручного `CREATE TABLE`?**  
   Миграции дают управляемую историю изменений схемы, воспроизводимость окружений и безопасный способ обновлять структуру БД между версиями.

4. **Как интеграционные тесты помогают в infrastructure layer?**  
   Они проверяют, что repository, API, DI и БД действительно работают вместе, а не только по отдельности в изоляции.

5. **Почему REST Controller не вызывает доменные модели напрямую?**  
   Потому что между HTTP и доменом должен стоять application layer, который управляет командами, запросами и orchestration use-case.

## Вывод

В `lab-05` реализован полноценный инфраструктурный слой Mini-LMS: SQLAlchemy repository-адаптеры, FastAPI REST API, конфигурация БД, docker-compose и интеграционные тесты. За счет этого порты из предыдущих лабораторных получили реальные адаптеры, а приложение стало запускаться как сервис, а не только как набор in-memory компонентов.
