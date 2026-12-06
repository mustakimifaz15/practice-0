# practice-0

A small Flask + SQLite REST API for managing a weapons inventory.

## Requirements

- Python 3.9+

## Setup

Create a virtual environment and install Flask:

```sh
python3 -m venv .venv
.venv/bin/pip install flask
```

## Run the app

Create the `weapons` table (safe to run again; it only creates the table if it is missing):

```sh
.venv/bin/python -c "import main; main.init_db()"
```

Start the development server:

```sh
.venv/bin/flask --app main run --debug --port 5001
```

The API is then available at http://127.0.0.1:5001. Stop it with `Ctrl+C`.

Port 5001 is used because on macOS port 5000 is usually taken by AirPlay Receiver.
`python main.py` also works (it creates the table itself) but runs on port 5000.

Check that it is up:

```sh
curl http://127.0.0.1:5001/api/health
```

## API

| Method | Path                      | Description                                   |
| ------ | ------------------------- | --------------------------------------------- |
| GET    | `/api/health`             | Health check                                  |
| GET    | `/api/weapons`            | List all weapons                              |
| POST   | `/api/add`                | Add a weapon (JSON body, all fields required) |
| PATCH  | `/api/edit/<weapon_id>`   | Update one or more fields of a weapon         |
| DELETE | `/api/remove/<weapon_id>` | Delete a weapon                               |

Weapon fields: `name`, `category`, `rarity`, `damage`, `durability`, `price_gold`, `stock`.

Example:

```sh
curl -X POST http://127.0.0.1:5001/api/add \
  -H "Content-Type: application/json" \
  -d '{"name":"Iron Sword","category":"sword","rarity":"common","damage":10,"durability":50,"price_gold":5,"stock":3}'
```

Data is stored in `database.db` in the project folder.
