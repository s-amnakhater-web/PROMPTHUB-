# PromptHub Deployment Guide

## 1. Prerequisites

- Python 3.12 or a compatible version
- pip
- Git
- Docker
- OpenSSL for generating a session secret

The following commands use Linux or GitHub Codespaces.

## 2. Local Setup

Create and activate a virtual environment.

```bash
python -m venv .venv
source .venv/bin/activate
```

Install dependencies.

```bash
python -m pip install -r requirements.txt
```

Set a session secret.

```bash
export SECRET_KEY="$(openssl rand -hex 32)"
```

Keep real secret keys outside the repository.

## 3. Database Setup

PromptHub uses SQLite.

Database location:

src/prompthub.db

Schema location:

src/models/schema.sql

The application initializes the database automatically.

Add sample data using:

```bash
python src/seed.py
```

The demo account email is demo@prompthub.example.

The password is selected during setup.

## 4. Run Locally

```bash
python src/app.py
```

Open http://127.0.0.1:5000.

For Codespaces, open port 5000 from the Ports tab.

## 5. Docker Deployment

Build the Docker image.

```bash
docker build -t prompthub .
```

Start the container.

```bash
docker run -d --name prompthub \
  -p 5050:5000 \
  -e SECRET_KEY="$(openssl rand -hex 32)" \
  prompthub
```

Check the running container.

```bash
docker ps
```

Insert sample data inside the container.

```bash
docker exec -it prompthub python seed.py
```

Open http://localhost:5050.

For Codespaces, open port 5050 from the Ports tab.

## 6. Verify Deployment

```bash
curl --fail http://localhost:5050/library
```

The application should return the library HTML page.

## 7. Container Management

View logs.

```bash
docker logs prompthub
```

Stop the container.

```bash
docker stop prompthub
```

Restart the container.

```bash
docker start prompthub
```

The default Docker setup stores database changes
inside the container. Removing the container also
removes its database.

## 8. Automated Testing

```bash
python -m unittest discover -s tests -v
```

Review the test output for failures and errors.

## 9. Continuous Integration

Workflow location:

.github/workflows/ci.yml

The workflow performs the following operations:

1. Checks out the repository.
2. Sets up Python.
3. Installs dependencies.
4. Executes automated tests.
5. Builds the Docker image.
6. Runs the container.
7. Checks the library endpoint.
8. Stops the container.

## 10. Troubleshooting

### Missing dependencies

Install the packages again using requirements.txt.

### Port already in use

Choose another available host port.

### Empty prompt library

Run the seed script in the same environment
as the application.

### Application fails to start

Check the container logs or terminal output.