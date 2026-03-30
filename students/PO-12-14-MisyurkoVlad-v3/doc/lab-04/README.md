# Лабораторная работа №4

## По дисциплине

`Проектирование интернет-систем`

## Тема

`Application Layer: Commands, Queries, Handlers`

## Вариант №3. Мини-LMS «Учись, не болей»

**Питч:** Короткие уроки, длинные знания.  
**Ядро домена:** курсы, задания, студенты, сдачи решений, оценивание.

## Цель работы

Реализовать прикладной слой Mini-LMS с разделением операций на команды и запросы по паттерну CQRS. Доменная модель из `lab-03` используется как источник бизнес-логики, а application layer отвечает за orchestration, валидацию примитивов, сохранение и публикацию событий.

## Команды

В `src/application/command/` реализованы immutable DTO:

1. `SubmitSolutionCommand`
   Поля: `assignment_id`, `student_id`, `file_name`
   Валидация: обязательность всех строковых полей.
2. `ReplaceSubmissionFileCommand`
   Поля: `submission_id`, `file_name`
   Валидация: обязательность идентификатора и имени файла.
3. `GradeSubmissionCommand`
   Поля: `submission_id`, `grade`
   Валидация: обязательность идентификатора и проверка, что `grade` является `int`.

## Command Handlers

В `src/application/command/handlers/` реализованы:

1. `SubmitSolutionHandler`
   Шаги: загрузка `Assignment`, сохранение файла, создание агрегата `Submission`, вызов доменных методов, сохранение, публикация событий, уведомление преподавателя.
   Возвращает: `submission_id`.
2. `ReplaceSubmissionFileHandler`
   Шаги: загрузка сдачи, сохранение нового файла, вызов `replace_file()`, сохранение и публикация событий.
   Возвращает: `None`.
3. `GradeSubmissionHandler`
   Шаги: загрузка сдачи, вызов `grade_submission()`, сохранение и публикация событий.
   Возвращает: `None`.

## Queries и Read DTO

В `src/application/query/` реализованы read-only запросы:

1. `GetSubmissionByIdQuery`
   Возвращает одну сдачу по идентификатору.
2. `ListSubmissionsByStudentQuery`
   Возвращает список сдач конкретного студента.

Read-модель `SubmissionDto` расположена в `src/application/query/dto/submission_dto.py` и содержит только поля для чтения: идентификаторы, статус, сведения о файле, время отправки и оценку.

## Query Handlers

В `src/application/query/handlers/` реализованы:

1. `GetSubmissionByIdHandler`
   Загружает доменную модель из репозитория и преобразует ее в `SubmissionDto`.
2. `ListSubmissionsByStudentHandler`
   Выполняет выборку из репозитория и возвращает список `SubmissionDto` без изменения состояния домена.

## Application Service

Фасад `SubmissionService` расположен в `src/application/service/submission_service.py`.

Он делегирует вызовы специализированным handlers:

| Метод | Тип | Результат |
|------|-----|-----------|
| `submit_solution(command)` | Command | `submission_id` |
| `replace_submission_file(command)` | Command | `None` |
| `grade_submission(command)` | Command | `None` |
| `get_submission_by_id(query)` | Query | `SubmissionDto` |
| `list_submissions_by_student(query)` | Query | `list[SubmissionDto]` |

## Интеграция с инфраструктурой

Для `lab-04` прикладной слой дополнен:

- портом `EventPublisher`;
- адаптером `LoggingEventPublisher`;
- расширенным `SubmissionRepository`, который теперь поддерживает `find_by_student_id(...)`;
- обновленным `DependencyContainer`, собирающим handlers и фасад;
- обновленным `SubmissionController`, который работает через command/query DTO.

## Тестирование

Тесты расположены в `src/mini-lms/tests/`:

- `test_command_handlers.py`
  Проверяет сохранение агрегата, публикацию доменных событий, уведомление преподавателя и обработку ошибки поиска.
- `test_query_handlers.py`
  Проверяет преобразование доменной модели в `SubmissionDto` и корректную выборку сдач по студенту.

Дополнительно остаются тесты доменного слоя из `lab-03`, поэтому application layer проверяется поверх уже протестированных инвариантов домена.

## Таблица критериев

| Критерий | Выполнено |
|----------|-----------|
| Команды (immutable DTO + валидация примитивов) | ✅ |
| Command Handlers | ✅ |
| Запросы и Read DTO | ✅ |
| Query Handlers | ✅ |
| Application Service (фасад) | ✅ |
| Unit-тесты handlers | ✅ |
| Документация | ✅ |

## Контрольные вопросы

1. **В чем разница между Command и Query?**  
   Command изменяет состояние системы и обычно возвращает только идентификатор или ничего, а Query не меняет состояние и возвращает DTO для чтения.

2. **Почему Command Handler возвращает ID, а не весь объект?**  
   Это не дает утекать доменной модели наружу и сохраняет CQRS-разделение: чтение подробного состояния делается отдельным query.

3. **Где должна выполняться валидация?**  
   Проверка примитивов делается в command/query DTO и handlers, а доменные инварианты защищаются только в domain layer.

4. **Можно ли вызывать Query из Command Handler?**  
   Технически можно, но это плохой сигнал. Лучше использовать repository и доменные объекты напрямую, чтобы не смешивать read и write paths.

5. **Зачем разделять внешний Request DTO и внутренний Command?**  
   Чтобы HTTP/API формат не был связан с внутренней структурой приложения и мог меняться независимо от application layer.

## Вывод

В `lab-04` поверх доменной модели Mini-LMS реализован прикладной слой по CQRS: команды изменяют состояние агрегата `Submission`, запросы возвращают отдельные read DTO, а фасад `SubmissionService` скрывает детали работы handlers. За счет этого application layer стал явным посредником между доменом и инфраструктурой и подготовил проект к следующей лабораторной по инфраструктурному слою.
