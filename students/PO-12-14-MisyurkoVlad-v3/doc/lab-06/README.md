# Лабораторная работа №6

## По дисциплине

`Проектирование интернет-систем`

## Тема

`Testing Strategy: unit, integration и E2E-тестирование`

## Вариант №3. Мини-LMS «Учись, не болей»

**Ядро домена:** курсы, задания, студенты, сдачи решений, оценивание.

## Цель работы

Построить стратегию тестирования для Mini-LMS и покрыть ключевые сценарии на трёх уровнях:

1. unit-тесты domain layer;
2. unit-тесты application layer;
3. integration и E2E-тесты для инфраструктуры и HTTP API.

## Стратегия тестирования

В проекте использована логика Test Pyramid:

- основание пирамиды составляют unit-тесты доменных сущностей, value objects, aggregate и domain events;
- следующий уровень составляют unit-тесты application handlers и query handlers с изолированными зависимостями;
- верхний уровень составляют integration и E2E-тесты, которые проходят через FastAPI controller, DI и persistence.

Такой подход позволяет быстро проверять бизнес-правила на нижнем уровне и отдельно подтверждать, что реальные адаптеры и HTTP-контракт работают вместе.

## Реализованные тесты

### 1. Unit-тесты Domain Layer

Файлы:

- `tests/test_value_objects.py`
- `tests/test_entities.py`
- `tests/test_aggregates.py`
- `tests/test_events.py`

Что проверяется:

- валидация `StudentEmail`, `Deadline`, `FileReference`;
- инварианты сущностей `Assignment`, `Course`, `Student`;
- поведение aggregate `Submission`;
- генерация и очистка domain events.

### 2. Unit-тесты Application Layer

Файлы:

- `tests/test_command_handlers.py`
- `tests/test_query_handlers.py`

Что проверяется:

- обработчики команд сохраняют aggregate и вызывают нужные порты;
- при выполнении use-case публикуются domain events;
- query handlers возвращают корректные DTO;
- ошибочные сценарии, например запрос несуществующей submission.

Для изоляции используются `Mock` и тестовые fake-репозитории.

### 3. Integration-тесты

Файл:

- `tests/test_integration.py`

Что проверяется:

- создание сдачи через HTTP `POST /api/submissions`;
- последующее чтение через `GET /api/submissions/{submission_id}`;
- выборка сдач студента через `GET /api/students/{student_id}/submissions`.

Тесты запускают реальное FastAPI-приложение через `TestClient`, пересобирают DI-контейнер и используют отдельную SQLite БД для каждого прогона. Это проверяет связку controller -> application -> repository -> database.

### 4. E2E-тест

Файл:

- `tests/test_e2e.py`

Полный пользовательский сценарий:

1. студент отправляет решение;
2. преподаватель выставляет оценку;
3. система возвращает обновлённую submission;
4. в списке сдач студента отражается итоговый статус `GRADED`.

Это отдельный end-to-end сценарий поверх HTTP API, который проверяет полную сквозную цепочку от запроса до сохранения состояния и чтения результата.

## Структура тестов

Тесты расположены в каталоге `src/mini-lms/tests`:

```text
tests/
├── conftest.py
├── test_value_objects.py
├── test_entities.py
├── test_aggregates.py
├── test_events.py
├── test_command_handlers.py
├── test_query_handlers.py
├── test_integration.py
└── test_e2e.py
```

## Инструменты

- `pytest` для запуска тестов;
- `unittest.mock` для unit-тестов application layer;
- `fastapi.testclient.TestClient` для integration/E2E;
- отдельная SQLite БД в `tests/.tmp_db` для изоляции инфраструктурных тестов.

## Команды запуска

Из каталога `students/PO-12-14-MisyurkoVlad-v3/src/mini-lms`:

```bash
python -m pytest tests -q
```

Запуск только end-to-end сценария:

```bash
python -m pytest tests/test_e2e.py -q
```

Запуск только integration-тестов:

```bash
python -m pytest tests/test_integration.py -q
```

## Результат проверки

Локально выполнен запуск:

```bash
python -m pytest tests -q
```

Результат после добавления E2E-сценария: `29 passed`

## Таблица критериев

| Критерий | Выполнено |
|----------|-----------|
| Unit-тесты Domain Layer | ✅ |
| Unit-тесты Application Layer | ✅ |
| Integration-тесты API/БД | ✅ |
| E2E-сценарий полного потока | ✅ |
| Документация по запуску | ✅ |

## Контрольные вопросы

1. **В чём разница между unit, integration и E2E-тестом?**  
   Unit-тест проверяет один класс или функцию в изоляции. Integration-тест проверяет взаимодействие нескольких компонентов, например controller, DI и repository. E2E-тест проходит полный пользовательский сценарий через внешнюю точку входа системы.

2. **Почему unit-тестов должно быть больше, чем E2E?**  
   Они быстрее, стабильнее, точнее локализуют ошибку и дешевле в сопровождении. E2E полезны для проверки сквозного поведения, но их мало и они дороже.

3. **Зачем отделять integration-тесты от unit-тестов?**  
   Потому что integration-тесты проверяют реальную сборку компонентов и инфраструктуру, а unit-тесты проверяют бизнес-логику без внешних зависимостей.

4. **Почему для backend-проекта допустим E2E без браузера?**  
   В данном случае внешней точкой входа системы является HTTP API. Полный бизнес-сценарий можно проверить через API-клиент без UI-слоя, и это всё равно остаётся end-to-end проверкой сервиса.

## Вывод

В `lab-06` для Mini-LMS оформлена практическая стратегия тестирования: unit-тесты защищают доменную и прикладную логику, integration-тесты проверяют сборку FastAPI и persistence, а отдельный E2E-сценарий подтверждает полный поток работы со сдачей решения. Это снижает риск регрессий и делает дальнейшее развитие проекта безопаснее.
