# Task Manager API
Python 3.11+. Из корня проекта в активном окружении выполните `python -m pip install -r requirements.txt`, затем `python -m uvicorn app.main:app --reload`.
Откройте http://127.0.0.1:8000/docs и создайте задачу через POST /api/v1/tasks с телом `{"title":"Защита"}`.
В первой работе задачи хранятся до перезапуска процесса.
В ЛР2 используется SQLite, настройка DATABASE_URL приведена в .env.example. Таблица создаётся при запуске.

С ЛР3 используйте новую базу app.db. Перед запуском сервера выполните `alembic upgrade head`. Если остался .env от ЛР2, обновите DATABASE_URL по .env.example. Откат одной версии на учебной копии — `alembic downgrade -1`.
С ЛР4 сначала создайте проект через POST /api/v1/projects с телом {"name":"Практикум"}, затем задачу через POST /api/v1/projects/{project_id}/tasks. В ЛР4 используется демонстрационный пользователь.
С ЛР5 зарегистрируйтесь через /api/v1/auth/register, войдите через /api/v1/auth/login, в Authorize вставьте только access_token. Без APP_SECRET_KEY токены сбрасываются при перезапуске. Роли назначаются оператором через python -m app.role EMAIL manager.
Тесты запускаются из корня командой python -m pytest -q. Каждый тест использует собственную временную БД.
Docker Desktop. Один раз выполните python setup_env.py, затем docker compose up --build -d --wait. Для проверки используйте docker compose ps и http://127.0.0.1:8000/health. Остановка — docker compose down.
