# Бронирование переговорных комнат

Сотрудник выбирает комнату по вместимости и оборудованию, смотрит свободные интервалы и создаёт бронь. На подтверждение есть 15 минут. Администратор управляет комнатами и справочником оборудования.

[Контракт API](openapi.yaml) · [Инженерные решения](DECISIONS.md) · [Исходное задание](TASK.md)

## Запуск с нуля

Нужны Docker с Compose v2 или новее и свободные порты 5432, 8000, 9000. Для запуска тестов на хосте используется Python 3.14. Команды выполняются из корня проекта в macOS или Linux.

Создайте локальный файл настроек один раз. Если уже есть рабочий `.env`, сохраните его. Для новой установки команда ниже создаёт случайные значения пароля PostgreSQL и ключа JWT.

```bash
python3 - <<'PY'
from pathlib import Path
from secrets import token_hex

if not Path(".env").exists():
    config = Path(".env.example").read_text()
    config = config.replace("change_me", token_hex(24))
    config = config.replace("replace_with_random_secret", token_hex(32))
    with open(".env", "x") as f:
        f.write(config)
PY
docker compose up -d --build --wait
docker compose ps
curl -fsS http://127.0.0.1:8000/api/v1/health
```

Ответ приложения — `{"status":"ok"}`. Compose запускает PostgreSQL 17 и локальную заглушку календаря. После их готовности контейнер приложения выполняет `alembic upgrade head`, создаёт недостающие учебные аккаунты и запускает Uvicorn. Для первого создания схемы нужна возможность установить расширение PostgreSQL `btree_gist`.

| Сервис | Адрес с компьютера | Адрес внутри Compose |
| --- | --- | --- |
| API | [Swagger UI](http://127.0.0.1:8000/docs) | http://app:8000/api/v1 |
| Календарь | http://127.0.0.1:9000 | http://calendar:9000 |
| PostgreSQL | localhost:5432 | db:5432 |

В локальном режиме приложение читает `CALENDAR_BASE_URL` из `.env`. В Compose эта переменная получает адрес контейнера календаря. Его можно переопределить через `COMPOSE_CALENDAR_URL`. Во время тестов оставьте локальную заглушку. `POSTGRES_PORT` управляет внешним портом базы. Если он занят, измените его в `.env`. Пароль базы задаётся при создании тома, изменение файла не меняет пароль в существующей базе.

## Проверка через Swagger

Тестовые учётные записи заданы в условии и предназначены только для локального стенда.

| Логин | Пароль | Роль |
| --- | --- | --- |
| admin | admin-secret | Администратор |
| alice | alice-secret | Сотрудник |
| bob | bob-secret | Сотрудник |

1. В `POST /auth/token` передайте `{"username":"admin","password":"admin-secret"}`. Скопируйте значение `access_token` в **Authorize** без кавычек и префикса Bearer.
2. Создайте комнату через `POST /resources` с телом `{"name":"Москва","capacity":10}`. Сохраните полученный ID.
3. Через `POST /equipment` добавьте `{"name":"Проектор"}`. Передайте его ID в `POST /resources/{resource_id}/equipment` в поле `equipment_id`. Повторная привязка вернёт 409. Фильтр `GET /resources?equipment_id=1` использует ID из справочника.
4. Войдите под Alice, замените токен в **Authorize**. Запросите `GET /resources/{resource_id}/availability?date=YYYY-MM-DD` с будущей рабочей датой.
5. В `POST /bookings` укажите заголовок `Idempotency-Key` с новым UUID и поля `resource_id`, `starts_at`, `ends_at`. Используйте время с часовым поясом, например 10:00–11:00 с суффиксом `+03:00`. Для повтора одной операции оставьте тот же UUID и тело.
6. Подтвердите бронь через `POST /bookings/{booking_id}/confirm`. Для отмены используйте `POST /bookings/{booking_id}/cancel`. В списке `GET /bookings` видны только свои брони.

Все пути в примерах заданы относительно `/api/v1`. При фильтрации по времени параметр `from` включается, `to` исключается. Ошибки содержат код, пояснение, детали и идентификатор запроса.

## Тесты

Используйте учебный стенд. Тесты создают записи в базе и временно переключают режим заглушки. Запускайте их последовательно, без параллельного запуска других наборов.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
export BASE_URL=http://127.0.0.1:8000/api/v1
export CALENDAR_STUB_URL=http://127.0.0.1:9000
python -m pytest -q
```

В каталоге `tests/acceptance` находятся 43 приёмочных сценария. В `tests/test_equipment.py` — 10 проверок расширения. Для отдельного запуска укажите путь после `pytest`.

## Обслуживание

```bash
docker compose logs --tail=80 app
docker compose exec app alembic current
docker compose down
```

Обычный `down` сохраняет именованный том PostgreSQL. После изменения исходного кода пересоберите сервисы командой запуска. Если порт занят локальным Uvicorn, остановите соответствующий процесс через Ctrl+C в его терминале.
