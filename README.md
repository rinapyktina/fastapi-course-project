# Task Manager API

Учебный сервис для ведения проектов, задач, тегов, комментариев и вложений.
Стек — Python 3.12, FastAPI, Pydantic 2, SQLAlchemy async, Alembic, SQLite / PostgreSQL 16, Argon2id, PyJWT, pytest, Ruff, Docker Compose.

## Быстрый старт на Windows

Нужны Python 3.11+ (рекомендуется 3.12), Git и запущенный Docker Desktop с Compose v2 для Linux-контейнеров. Распакуйте архив полностью. В папке с Dockerfile откройте PowerShell и выполните

    py deploy.py

Скрипт один раз генерирует секреты в .env, выполняет docker compose up --build -d --wait и показывает состояние сервисов. На Linux используйте python3 вместо py. Для повторного запуска достаточно одной команды docker compose up --build -d --wait. Для первого запуска понадобится интернет.

Откройте [Swagger UI](http://127.0.0.1:8000/docs), [OpenAPI](http://127.0.0.1:8000/openapi.json) или [проверку БД](http://127.0.0.1:8000/health). Интерфейс проекта — Swagger UI. На корневом пути / страницы нет.

## Локальный запуск без Docker (SQLite)

Из корня проекта в PowerShell

    py -3.12 -m venv .venv
    .\.venv\Scripts\python.exe -m pip install -r requirements.txt
    .\.venv\Scripts\python.exe setup_env.py
    .\.venv\Scripts\alembic.exe upgrade head
    .\.venv\Scripts\python.exe -m uvicorn app.main:app --reload

Если установлен только Python 3.11, замените -3.12 на -3.11. Не запускайте одновременно два сервера на порту 8000. Данные локального режима и Compose хранятся отдельно.

## Демонстрация по шагам

В /docs нажимайте Try it out, заменяйте пример и нажимайте Execute. Все пути ниже начинаются с /api/v1. Подставляйте возвращённые id вместо 1. В примерах используйте свой учебный пароль минимум из 8 символов.

1. POST /auth/register — `{"email":"anna@example.com","name":"Анна","password":"<ваш пароль>"}`. Ожидается 201.
2. POST /auth/login — `{"email":"anna@example.com","password":"<ваш пароль>"}`. Скопируйте только значение access_token без кавычек, вверху нажмите Authorize, вставьте его без слова Bearer. Не включайте токены в скриншоты.
3. GET /users/me возвращает профиль. Для обновления токенов используйте POST /auth/refresh с телом `{"refresh_token":"<значение>"}`. Повторите Authorize с новым access_token.
4. POST /projects — `{"name":"Практикум"}`. Запишите id.
5. POST /projects/1/tasks — `{"title":"Защита","status":"in_progress","tags":["backend"]}`. Для изменения используйте PUT /tasks/1 с полным телом и статусом done. Пропущенные необязательные поля заменятся значениями по умолчанию.
6. GET /tasks?status=done&project_id=1&tag=backend&sort_by=created_at&order=desc&page=1&size=10 возвращает items, total, page, size, pages.
7. POST /tasks/1/comments — `{"text":"Готово"}`. POST /tasks/1/attachments — выберите файл TXT в UTF-8, PDF, PNG или JPG до 5 МиБ. GET /attachments/1 скачивает файл. Журнал события виден через docker compose logs api.
8. Для проверки 403 войдите вторым пользователем и запросите чужой проект. Для 401 выйдите через Logout и запросите профиль. Для 422 задайте size=0. Для 404 запросите отсутствующую задачу после входа.

## Права

Регистрация выдаёт user. Владелец или admin управляет проектом и добавляет участников через PUT /projects/1/members/2. Участники читают данные, создают задачи и комментарии. Изменять и удалять задачу могут её автор, владелец проекта, manager в своём проекте и admin. Роль назначает оператор командой `docker compose exec api python -m app.role anna@example.com manager`. Задачи до ЛР4 без проекта доступны администратору. Демопользователь ЛР4 без хэша войти не может.

## Настройки и данные

.env.example содержит образец. setup_env.py дополняет .env без перезаписи существующих ключей. Не публикуйте .env.

| Переменная | Назначение |
|---|---|
| DATABASE_URL | Локально sqlite+aiosqlite:///./app.db. Compose задаёт адрес db через asyncpg. |
| POSTGRES_PASSWORD | Пароль БД для Compose, генерируется автоматически. Сохраните вместе с доступом к тому, не меняйте после инициализации. |
| APP_SECRET_KEY | Случайный ключ JWT от 32 символов. Без него локально токены сбрасываются после перезапуска. |
| ACCESS_TOKEN_EXPIRE_MINUTES | Срок доступа, по умолчанию 30 минут. Refresh действует 7 дней. |
| UPLOAD_DIR | Локально uploads, в Compose /srv/uploads. |

## Проверки и деплой

В PowerShell после локальной установки

    .\.venv\Scripts\python.exe -m pytest -q
    .\.venv\Scripts\ruff.exe check .
    .\.venv\Scripts\alembic.exe current
    .\.venv\Scripts\alembic.exe check

Тесты создают отдельные базы и каталоги. Для проверки отката на пустой учебной копии выполните alembic downgrade -1, затем alembic upgrade head. Откат может удалить данные. Для новой модели создайте alembic revision --autogenerate -m "описание" и проверьте операции upgrade и downgrade.

Локальный деплой — py deploy.py. При запуске api применяет миграции после готовности db. Проверьте docker compose ps, создайте проект, выполните docker compose down и docker compose up -d --wait, снова войдите и запросите список проектов. Именованные тома pgdata и uploads сохраняют данные. Для остановки используйте docker compose down без -v.

После push или pull request в GitHub файл .github/workflows/ci.yml запускает lint и test, затем build со сборкой и проверкой /health. Результат виден во вкладке Actions.

## Ветки

git branch показывает этапы lab-01-basic-api … lab-10-cicd. main совпадает с последней работой. Остановите сервер перед переключением. Для старых веток используйте отдельные рабочие папки, например git worktree add ../lab01 lab-01-basic-api. Установите требования из соответствующей ветки. В ЛР1–2 запуск без Alembic, с ЛР3 сначала alembic upgrade head. С ЛР4 задачи создаются внутри проекта. С ЛР5 нужен вход.
