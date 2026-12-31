# menuboard-app

A small web app with the menu shown on the menuboard kiosk.

- `GET /` — the page displayed on the kiosk screen
- `GET /api/menu` — list of menu items
- `POST /api/menu` — add an item, e.g. `{"name": "Tomato soup", "price": "12.50"}`
- `DELETE /api/menu/{id}` — remove an item
- `GET /health` — reports whether the app can reach its database

Built with FastAPI and PostgreSQL.

## Run

```sh
docker compose up --build
```

The page is at http://localhost:8000 and the interactive API docs at http://localhost:8000/docs.

Add an item:

```sh
curl -X POST http://localhost:8000/api/menu \
     -H 'Content-Type: application/json' \
     -d '{"name": "Tomato soup", "price": "12.50"}'
```

## Test and lint

The tests need PostgreSQL. They empty the menu table, so use the local development database only.

```sh
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt -r requirements-dev.txt

docker compose up -d db
.venv/bin/python -m pytest
.venv/bin/ruff check .
.venv/bin/ruff format --check .
```
