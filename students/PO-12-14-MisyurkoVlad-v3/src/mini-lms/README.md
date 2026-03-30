# Mini-LMS

Единый проект для всех лабораторных работ по варианту 3.

## Текущий этап

На `lab-05` поверх domain и application слоев реализован infrastructure layer: FastAPI API, SQLAlchemy repository, конфигурация БД и docker-compose для PostgreSQL.

## Слои

- `src/domain/` — доменные сущности и исключения;
- `src/domain/entities/` — entity-модели;
- `src/domain/value_objects/` — immutable value objects;
- `src/domain/events/` — доменные события;
- `src/application/` — порты и application service;
- `src/infrastructure/` — адаптеры и DI-конфигурация.

## Что реализовано в lab-05

- SQLAlchemy-модели `AssignmentOrm` и `SubmissionOrm`;
- repository-адаптеры для `AssignmentRepository` и `SubmissionRepository`;
- FastAPI router с endpoint-ами для отправки, чтения, обновления и оценки сдач;
- database bootstrap и сидирование базового задания;
- `docker-compose.yml` для запуска приложения и PostgreSQL;
- интеграционные тесты API на SQLite через `TestClient`.

## Центральный use-case

`Студент отправляет решение задания на проверку`

## Принцип зависимостей

Зависимости направлены внутрь:

`infrastructure -> application -> domain`

Доменный слой не зависит от контроллеров, файлового хранилища и конкретных реализаций репозиториев.
