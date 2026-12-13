# Flask + tests + GitHub Actions CI

[← Back to all guides: It Works On My Container](https://github.com/7thQuark/it-works-on-my-container)

Build a small Flask task app with pytest tests, run it in Docker, and add a GitHub Actions workflow that tests it and builds the image on every push. You only need Docker installed (and a GitHub repo for the CI part).

**You'll end up with:**

```
github-actions-ci/
├── app.py                    # the Flask app (tasks kept in memory)
├── tests/test_app.py         # pytest tests
├── pytest.ini                # lets tests import app.py
├── requirements.txt          # Python packages
├── Dockerfile                # how to build the app image
├── .dockerignore
├── docker-compose.yml        # runs the app
├── .github/workflows/ci.yml  # the CI pipeline
└── .gitignore
```

## 1. Make the project folder

```bash
mkdir -p github-actions-ci/tests github-actions-ci/.github/workflows && cd github-actions-ci
```

## 2. Python packages

Copy into **`requirements.txt`**:

```
flask==3.0.3
pytest==8.3.3
```

## 3. The app

Tasks live in a Python list, so they reset when the app restarts.

Copy into **`app.py`**:

```python
from flask import Flask, jsonify, request

app = Flask(__name__)

tasks = []
next_id = 1


@app.route("/")
def home():
    return "Welcome to the Flask Application."


@app.route("/tasks", methods=["GET"])
def get_tasks():
    return jsonify(tasks)


@app.route("/tasks", methods=["POST"])
def add_task():
    global next_id
    data = request.get_json(silent=True) or {}
    title = data.get("title")
    if not title:
        return jsonify({"error": "title is required"}), 400
    task = {"id": next_id, "title": title}
    next_id += 1
    tasks.append(task)
    return jsonify(task), 201


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
```

| Route | Does |
|---|---|
| `GET /` | Welcome message |
| `GET /tasks` | List all tasks |
| `POST /tasks` | Add a task: `{"title": "..."}` |

## 4. The tests

Copy into **`tests/test_app.py`**:

```python
import pytest

import app as app_module


@pytest.fixture
def client():
    app_module.tasks.clear()
    app_module.next_id = 1
    return app_module.app.test_client()


def test_home(client):
    assert client.get("/").status_code == 200


def test_add_and_list(client):
    r = client.post("/tasks", json={"title": "Buy milk"})
    assert r.status_code == 201
    assert r.get_json() == {"id": 1, "title": "Buy milk"}
    assert client.get("/tasks").get_json() == [{"id": 1, "title": "Buy milk"}]


def test_title_required(client):
    assert client.post("/tasks", json={}).status_code == 400
```

Copy into **`pytest.ini`**:

```
[pytest]
pythonpath = .
```

## 5. The Dockerfile

Copy into **`Dockerfile`**:

```dockerfile
FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE 5000
CMD ["python", "app.py"]
```

Copy into **`.dockerignore`**:

```
__pycache__/
.pytest_cache/
.github/
.git/
```

## 6. Docker Compose

Runs the app on port **8010**. The same service also runs the tests (next step).

Copy into **`docker-compose.yml`**:

```yaml
services:
  app:
    build: .
    ports:
      - "8010:5000"
```

## 7. The CI workflow

On every push and pull request, GitHub installs Python 3.12, runs the tests, and builds the Docker image.

Copy into **`.github/workflows/ci.yml`**:

```yaml
name: CI

on:
  push:
  pull_request:

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - run: pip install -r requirements.txt
      - run: pytest
      - run: docker build -t app .
```

Copy into **`.gitignore`**:

```
__pycache__/
.pytest_cache/
.env
```

## 8. Run it

```bash
docker compose up --build
```

Open <http://localhost:8010>.

## 9. Try it

```bash
# run the tests inside Docker
docker compose run --rm app pytest

# add and list a task
curl -X POST localhost:8010/tasks -H "Content-Type: application/json" -d '{"title":"Buy milk"}'
curl localhost:8010/tasks
```

## 10. See CI run

The workflow only runs on GitHub. Push this folder to a new GitHub repo, then open the repo's **Actions** tab to watch it. (The YAML was checked to parse locally, but the pipeline itself has not been run until you push.)

## Stop and clean up

| Command | Does |
|---|---|
| `Ctrl+C` | Stop |
| `docker compose down` | Remove containers |
