# RE Platform MVP

Мінімальний backend: mock-інгестія оголошень, фейковий AI-аналіз, Taskiq + Redis.

## Запуск

```bash
docker compose up --build
```

API: http://localhost:8000/docs

## Перевірка

```bash
curl -X POST http://localhost:8000/admin/run-ingestion
curl http://localhost:8000/listings
```

Після першого запуску — 3 оголошення з `investment_score` і `summary`.

Повторний `run-ingestion` — `skipped: 3` (дедуплікація за `external_id`).

## Структура

```
app/
  api/          # маршрути FastAPI
  core/         # config, db, redis
  models/       # Listing, AIAnalysis
  ingestion/    # mock-дані
  analysis/     # fake AI
  services/     # бізнес-логіка
  tasks/        # Taskiq jobs
```
