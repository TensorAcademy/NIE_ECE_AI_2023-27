# Docker Tutorial — NIE ECE AI 2023-27

A hands-on Docker tutorial using this FastAPI project as a working example.

---

## Table of Contents

1. [What is Docker?](#what-is-docker)
2. [Prerequisites](#prerequisites)
3. [Core Concepts](#core-concepts)
4. [Project Structure](#project-structure)
5. [Understanding the Dockerfile](#understanding-the-dockerfile)
6. [Building the Docker Image](#building-the-docker-image)
7. [Running a Container](#running-a-container)
8. [Testing the Application](#testing-the-application)
9. [Useful Docker Commands](#useful-docker-commands)
10. [Docker Compose (Optional)](#docker-compose-optional)
11. [Best Practices](#best-practices)
12. [Troubleshooting](#troubleshooting)

---

## What is Docker?

Docker is a platform that lets you package an application along with **all of its dependencies** into a standardised unit called a **container**. Containers run the same way on any machine — your laptop, a colleague's PC, or a cloud server — eliminating the classic "it works on my machine" problem.

| Traditional Deployment | Docker Deployment |
|---|---|
| Install Python manually | Python is inside the image |
| Manage dependencies per machine | Dependencies are frozen in the image |
| "Works on my machine" issues | Identical environment everywhere |

---

## Prerequisites

| Tool | Install Guide |
|---|---|
| **Docker Engine** | [docs.docker.com/get-docker](https://docs.docker.com/get-docker/) |
| **Git** | [git-scm.com](https://git-scm.com/) |

Verify your installation:

```bash
docker --version    # e.g. Docker version 27.x.x
docker info         # Should print system-wide information without errors
```

---

## Core Concepts

### Image vs Container

- **Image** — A read-only blueprint/template. Think of it as a snapshot of your application + environment.
- **Container** — A running instance of an image. You can create many containers from the same image.

```
 ┌─────────────────────────────────────┐
 │           Docker Image              │
 │  (Python 3.11 + FastAPI + your code)│
 └──────────────┬──────────────────────┘
                │  docker run
        ┌───────┴───────┐
        ▼               ▼
   Container 1      Container 2
   (port 8000)      (port 9000)
```

### Dockerfile

A text file containing step-by-step instructions to build an image. Each instruction creates a **layer** that Docker caches for fast rebuilds.

### Registry

A remote storage for images (e.g. [Docker Hub](https://hub.docker.com/)). You `push` images to a registry and `pull` them on other machines.

---

## Project Structure

```
NIE_ECE_AI_2023-27/
├── Dockerfile          # Instructions to build the Docker image
├── requirements.txt    # Python dependencies
├── main.py             # FastAPI application entry point
├── helloworld.py       # Helper module
└── README.md           # This file
```

---

## Understanding the Dockerfile

Below is the project's `Dockerfile` with a line-by-line explanation:

```dockerfile
# 1. Base image — start from an official slim Python 3.11 image
FROM python:3.11-slim

# 2. Environment variables
#    - PYTHONDONTWRITEBYTECODE=1  → don't create .pyc files (smaller image)
#    - PYTHONUNBUFFERED=1         → print logs immediately (useful for debugging)
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# 3. Set the working directory inside the container
WORKDIR /app

# 4. Copy requirements first (leverages Docker layer caching)
COPY requirements.txt .

# 5. Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# 6. Copy the rest of the application code
COPY . .

# 7. Document which port the app listens on
EXPOSE 8000

# 8. Default command to run when the container starts
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Why copy `requirements.txt` before the rest of the code?

Docker caches each layer. If your code changes but `requirements.txt` stays the same, Docker reuses the cached dependency layer — making rebuilds **much faster**.

---

## Building the Docker Image

Navigate to the project directory and build the image:

```bash
docker build -t nie-fastapi-app .
```

| Flag | Meaning |
|---|---|
| `-t nie-fastapi-app` | Tag (name) the image as `nie-fastapi-app` |
| `.` | Build context — the current directory |

You should see output like:

```
[+] Building 45.2s (10/10) FINISHED
 => [1/5] FROM python:3.11-slim
 => [2/5] WORKDIR /app
 => [3/5] COPY requirements.txt .
 => [4/5] RUN pip install --no-cache-dir -r requirements.txt
 => [5/5] COPY . .
 => exporting to image
 => => naming to docker.io/library/nie-fastapi-app
```

Verify the image was created:

```bash
docker images
```

```
REPOSITORY        TAG       IMAGE ID       CREATED          SIZE
nie-fastapi-app   latest    a1b2c3d4e5f6   10 seconds ago   ~350MB
```

---

## Running a Container

### Basic Run

```bash
docker run -p 8000:8000 nie-fastapi-app
```

| Flag | Meaning |
|---|---|
| `-p 8000:8000` | Map host port 8000 → container port 8000 |

### Detached Mode (run in the background)

```bash
docker run -d -p 8000:8000 --name my-api nie-fastapi-app
```

| Flag | Meaning |
|---|---|
| `-d` | Detached mode (runs in background) |
| `--name my-api` | Assign a human-readable name to the container |

### Run on a Different Port

```bash
docker run -d -p 9000:8000 --name my-api-alt nie-fastapi-app
```

Now the API is available at `http://localhost:9000`.

---

## Testing the Application

Once the container is running, test the API:

### Using curl

```bash
curl http://localhost:8000/Hello
```

Expected response:

```json
{"message": "Hello, World!"}
```

### Using a Browser

Open [http://localhost:8000/Hello](http://localhost:8000/Hello) in your browser.

### FastAPI Auto-Docs

FastAPI automatically generates interactive API docs:

- **Swagger UI**: [http://localhost:8000/docs](http://localhost:8000/docs)
- **ReDoc**: [http://localhost:8000/redoc](http://localhost:8000/redoc)

---

## Useful Docker Commands

### Container Management

```bash
# List running containers
docker ps

# List all containers (including stopped)
docker ps -a

# Stop a running container
docker stop my-api

# Start a stopped container
docker start my-api

# Restart a container
docker restart my-api

# Remove a stopped container
docker rm my-api

# Force remove a running container
docker rm -f my-api
```

### Debugging & Logs

```bash
# View container logs
docker logs my-api

# Follow logs in real-time
docker logs -f my-api

# Open a shell inside a running container
docker exec -it my-api /bin/bash

# Inspect container details (IP, ports, env vars, etc.)
docker inspect my-api
```

### Image Management

```bash
# List all images
docker images

# Remove an image
docker rmi nie-fastapi-app

# Remove all unused images
docker image prune

# Remove ALL unused Docker resources (images, containers, networks)
docker system prune
```

---

## Docker Compose (Optional)

For more complex setups (multiple services, databases, etc.), use Docker Compose.

Create a `docker-compose.yml` file:

```yaml
version: "3.9"

services:
  api:
    build: .
    ports:
      - "8000:8000"
    environment:
      - PYTHONUNBUFFERED=1
    restart: unless-stopped
```

### Compose Commands

```bash
# Build and start all services
docker compose up --build

# Run in detached mode
docker compose up -d --build

# Stop all services
docker compose down

# View logs
docker compose logs -f
```

---

## Best Practices

### 1. Use a `.dockerignore` file

Create a `.dockerignore` to exclude unnecessary files from the build context:

```
.git
__pycache__
*.pyc
.env
.venv
*.egg-info
.DS_Store
```

### 2. Pin dependency versions

Use version ranges in `requirements.txt` (as this project does) to ensure reproducible builds:

```
numpy>=1.24,<2.0
fastapi>=0.110,<1.0
```

### 3. Use slim/alpine base images

`python:3.11-slim` is much smaller than the full `python:3.11` image, reducing build time and storage.

### 4. Leverage layer caching

Copy dependency files **before** application code so that `pip install` only re-runs when dependencies actually change.

### 5. Run as non-root user (production)

For production deployments, add a non-root user:

```dockerfile
RUN adduser --disabled-password --gecos "" appuser
USER appuser
```

### 6. Use multi-stage builds for production

```dockerfile
# Stage 1: Install dependencies
FROM python:3.11-slim AS builder
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

# Stage 2: Copy only what's needed
FROM python:3.11-slim
WORKDIR /app
COPY --from=builder /install /usr/local
COPY . .
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

---

## Troubleshooting

| Problem | Solution |
|---|---|
| `docker: command not found` | Install Docker — see [Prerequisites](#prerequisites) |
| `permission denied` on Linux | Add your user to the docker group: `sudo usermod -aG docker $USER`, then log out and back in |
| Port already in use | Stop the conflicting process or use a different port: `-p 9000:8000` |
| Container exits immediately | Check logs: `docker logs <container-name>` |
| `ModuleNotFoundError` inside container | Make sure the module is listed in `requirements.txt` and rebuild: `docker build --no-cache -t nie-fastapi-app .` |
| Old code running after changes | Rebuild the image: `docker build -t nie-fastapi-app .` — Docker may be using a cached layer |

---

## Quick Reference Cheat Sheet

```bash
# Build
docker build -t nie-fastapi-app .

# Run
docker run -d -p 8000:8000 --name my-api nie-fastapi-app

# Test
curl http://localhost:8000/Hello

# Logs
docker logs -f my-api

# Stop & Clean
docker stop my-api && docker rm my-api
```

---

> **Prepared for NIE ECE AI 2023-27 Batch**