# Task Manager API · ЛР №3

Запуск из корня ветки lab-03-alembic в виртуальном окружении Python 3.11+.

    python -m pip install -r requirements.txt
    python -m uvicorn app.main:app --reload

Для первого запуска используйте отдельную базу SQLite без таблиц от ЛР №2. По умолчанию это app.db. Другой адрес задаётся в DATABASE_URL по образцу .env.example. Запускайте один процесс приложения. До приёма запросов lifespan применяет все недостающие ревизии Alembic до head. При ошибке сервер не переходит в рабочее состояние.

Откройте http://127.0.0.1:8000/docs и создайте задачу через POST /api/v1/tasks с телом `{"title":"Защита","status":"in_progress"}`. После перезапуска проверьте GET /api/v1/tasks.

Для демонстрации на учебной копии остановите сервер, выполните `alembic current`, затем `alembic downgrade -1` и снова `alembic current`. Откат 002 удаляет столбец status и его значения. Запустите сервер повторно и проверьте `alembic current` (002, head). Для ручного применения без сервера доступна команда `alembic upgrade head`.
