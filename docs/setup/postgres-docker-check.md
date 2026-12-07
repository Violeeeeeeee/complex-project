# PostgreSQL in Docker: environment check (Sprint 0)

| | |
|---|---|
| **Author** | Abdullayev Dinmukhammed |
| **Date** | 2026-11-18 |
| **Areas** | 4 (ETL/ELT) + 5 (Warehouse and SQL) |
| **Related to** | US-06, NFR-05 |

## Environment

| Component | Version |
|---|---|
| OS | Windows 11 |
| Git | 2.56.1.windows.1 |
| Docker Desktop | 29.9.3 (WSL 2 backend, per-user install) |
| PostgreSQL (image) | `postgres:17` → 17.12 |
| Python | 3.14.10 |
| Editor | VS Code |

## Setup from scratch

1. **Git**: git-scm.com → "64-bit Git for Windows Setup". Default options, except:
   editor = VS Code; default branch name = `main`; credential helper = Git Credential Manager.
2. Git configuration:
   ```
   git config --global user.name "First Last"
   git config --global user.email "your-github-email"
   git config --global init.defaultBranch main
   git config --global core.editor "code --wait"
   ```
3. **Docker Desktop**: per-user install, **WSL 2** backend. Restart the computer after installation.
   First start: Accept the agreement; Docker account sign-in can be skipped.
4. Docker check:
   ```
   docker --version
   docker run hello-world
   ```
   Expected: `Hello from Docker!`
5. **Python 3.14.10**: python.org → "Windows installer (64-bit)", tick **Add python.exe to PATH**.
   Check: `python --version`.

## PostgreSQL check

```
docker run --name pg-test -e POSTGRES_PASSWORD=postgres -p 5432:5432 -d postgres:17
docker ps
docker exec -it pg-test psql -U postgres -c "SELECT version();"
docker exec -it pg-test psql -U postgres -c "CREATE SCHEMA staging; CREATE SCHEMA core; CREATE SCHEMA mart;"
docker exec -it pg-test psql -U postgres -c "\dn"
docker stop pg-test
docker rm pg-test
```

**Result:**
- the container started, status `Up`, port `5432` mapped;
- `SELECT version()` → `PostgreSQL 17.12 (Debian 17.12-1.pgdg13+1) ... 64-bit`;
- schemas `staging`, `core`, `mart` were created; `\dn` lists them together with `public`.

## Problems and fixes

| Problem | Cause | Fix |
|---|---|---|
| `Conflict. The container name "/pg-test" is already in use` | `docker run` was run again with the same name while the container already existed | Nothing to do (the container is already running) or remove it: `docker rm -f pg-test` |
| `docker` / `git` / `python` not found in the VS Code terminal right after installation | VS Code does not see the updated PATH | Close VS Code completely and open it again |
| The Terminal menu is not visible in VS Code | The menu bar is collapsed into "···" | `··· → Terminal → New Terminal` or `` Ctrl + ` `` |

## Time

Installing everything from scratch (Git, Docker Desktop with a restart, Python) and checking PostgreSQL took **about 45–50 minutes**.
This meets NFR-05 (environment can be rebuilt from scratch in under 2 hours).

## Conclusions for US-06 / README

- Docker Desktop on Windows needs **WSL 2** and a restart; this should be in the README.
- For the project, use **`docker-compose.yml`** instead of `docker run`: pinned image version (`postgres:17`), a volume to keep data, password and port in a `.env` file (not committed).
- Create the `staging`, `core` and `mart` schemas automatically with an SQL script on first start (folder `sql/`).
- If port `5432` is already used by a local PostgreSQL, change the mapping to `5433:5432`.