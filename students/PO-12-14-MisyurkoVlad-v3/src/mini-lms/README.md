# Mini-LMS

Единый проект для всех лабораторных работ по варианту 3.

## Текущий этап

На `lab-04` поверх доменного слоя реализован application layer с CQRS-разделением на команды, запросы, handlers и фасад `SubmissionService`.

## Слои

- `src/domain/` — доменные сущности и исключения;
- `src/domain/entities/` — entity-модели;
- `src/domain/value_objects/` — immutable value objects;
- `src/domain/events/` — доменные события;
- `src/application/` — порты и application service;
- `src/infrastructure/` — адаптеры и DI-конфигурация.

## Что реализовано в lab-04

- команды `SubmitSolutionCommand`, `ReplaceSubmissionFileCommand`, `GradeSubmissionCommand`;
- query DTO для чтения одной сдачи и списка сдач студента;
- отдельные command/query handlers с сохранением агрегатов и публикацией событий;
- фасад `SubmissionService`, скрывающий детали orchestration;
- тесты `tests/` покрывают и доменный слой, и application handlers.

## Центральный use-case

`Студент отправляет решение задания на проверку`

## Принцип зависимостей

Зависимости направлены внутрь:

`infrastructure -> application -> domain`

Доменный слой не зависит от контроллеров, файлового хранилища и конкретных реализаций репозиториев.
