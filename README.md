# LibraryM

LibraryM is a small **online library management** demo. Librarians maintain a book catalog, members borrow and return titles, and administrators manage users. The app uses **role-based access**, **password authentication** with an **HttpOnly session cookie**, and **TOTP MFA** for members before they can borrow. Loans are **15 days**; inventory (`copiesAvailable`) stays consistent when books are borrowed or returned.

The codebase is split into a **Next.js** UI (`frontend/`), an **Express** API with **Prisma** (`backend/`), and **MongoDB** for persistence. Everything can be run with **Docker Compose** using three services: `frontend`, `backend`, and `database`.

---

## Features

- **Roles:** Admin (user management), Librarian (catalog and loan desk), Member (browse, MFA, borrow/return).
- **Auth:** Sign-up for Member and Librarian; Admin accounts are created by an admin only. Optional MFA step at login when MFA is enabled.
- **MFA:** Members set up TOTP in the dashboard before borrowing (enforced by the API).
- **Catalog:** Books with categories, optional ISBN, and Open Library cover URLs when applicable.
- **Loans:** Borrow/return flows with due dates; librarians and admins see active loans across members.

---

## Tech stack

| Area | Technology |
|------|----------------|
| Frontend | Next.js (App Router), React, Tailwind CSS |
| Backend | Express, Zod, Prisma |
| Database | MongoDB 7 (single-node replica set `rs0` for Prisma transactions) |
| Security (demo) | `bcryptjs` passwords, `jose` HS256 session JWT in HttpOnly cookie |

The browser only talks to the **Next.js origin**; `/api/*` is **rewritten** to the backend so cookies stay first-party (see `frontend/next.config.ts` and `BACKEND_INTERNAL_URL`).

---

## Repository layout

```
├── docker-compose.yml    # frontend + backend + MongoDB
├── .env.example          # copy to .env; set AUTH_SECRET (32+ chars) in production
├── frontend/             # Next.js app (port 3000 in Compose)
│   ├── Dockerfile
│   └── src/              # pages, components, middleware
├── backend/              # Express API (port 4000 inside the network)
│   ├── Dockerfile
│   ├── prisma/           # schema, seed, seed data
│   └── src/              # HTTP server and /api routes
```

---

## Requirements

- **Docker:** Docker Engine 24+ and Docker Compose V2 (for the recommended workflow), **or**
- **Local:** Node.js 22+, npm, and a reachable MongoDB instance that supports a replica set (same URL shape as in the examples below).

---

## How to run (Docker Compose)

This is the simplest way to run the full stack.

### 1. Environment

From the repository root:

```bash
cp .env.example .env
```

Edit `.env` and set a long random **`AUTH_SECRET`** (at least 32 characters) for anything beyond local tinkering. Compose loads this file automatically.

Optional variables (see `.env.example`):

- **`BACKEND_PUBLISH`** — host port mapped to the API (default **14000**). The API inside Docker still listens on **4000**; only the published host port changes.

### 2. Start the stack

```bash
docker compose up --build -d
```

On first start (and after empty volumes), the **backend** container:

1. Ensures the MongoDB replica set is initialized.
2. Runs **`prisma db push`**.
3. Runs **`prisma db seed`** (demo users and sample books; idempotent enough for demos).

### 3. Open the app

| What | URL |
|------|-----|
| **Web app (main UI)** | [http://localhost:3000](http://localhost:3000) |
| **API health check** | [http://localhost:14000/health](http://localhost:14000/health) (default host port; change if you set `BACKEND_PUBLISH`) |

### 4. Useful commands

```bash
docker compose logs -f frontend   # follow UI logs
docker compose logs -f backend      # follow API logs
docker compose down                 # stop containers
docker compose down -v              # stop and remove Mongo data volume
```

### Port conflicts

- **3000** in use: change the `frontend` service `ports` mapping in `docker-compose.yml` (e.g. `"3001:3000"`).
- **14000** in use: set `BACKEND_PUBLISH` in `.env` to another free port.
- **27018** in use: change the `database` service `ports` mapping if you need host access to MongoDB.

---

## How to run from Docker Hub

Use this when **frontend** and **backend** images are already on Docker Hub (for example after following [Publishing images to Docker Hub](#publishing-images-to-docker-hub)) and you want to run the stack **without** building from this repository’s Dockerfiles.

### 1. Clone the repo and configure `.env`

You still need **`docker-compose.yml`** (for MongoDB, networking, ports, and env wiring) and a root **`.env`** with **`AUTH_SECRET`** (same as the Compose workflow above):

```bash
git clone <repository-url>
cd <repository-directory>
cp .env.example .env
# edit .env — set AUTH_SECRET (32+ characters for anything beyond local demos)
```

### 2. Pull images and tag them for Compose

`docker-compose.yml` references local image names **`frontend:latest`** and **`backend:latest`**. Pull the Hub images, then retag them to match:

```bash
docker pull yashborkar/frontend:latest
docker pull yashborkar/backend:latest
docker tag yashborkar/frontend:latest frontend:latest
docker tag yashborkar/backend:latest backend:latest
```

If you use different Hub repository names, adjust the `docker pull` lines; the **`docker tag … frontend:latest`** and **`… backend:latest`** lines must stay as shown so Compose picks them up.

### 3. Start the stack without building

From the repository root:

```bash
docker compose up -d --no-build
```

`--no-build` tells Compose to use the images you tagged in step 2 instead of building from `./frontend` and `./backend`. The **database** service still uses the public **`mongo:7`** image. First startup behavior (replica set init, `prisma db push`, seed) is the same as in [How to run (Docker Compose)](#how-to-run-docker-compose).

### 4. Open the app

Use the same URLs as in the Compose section: web UI [http://localhost:3000](http://localhost:3000), API health [http://localhost:14000/health](http://localhost:14000/health) (or the host port you set with **`BACKEND_PUBLISH`**).

---

## Deploy on Railway

Deploy from [Railway](https://railway.com/new) as **three components**: a MongoDB-compatible database, the **backend** API, and the **Next.js frontend**. Use **private networking** so the UI container calls the API over Railway’s internal network (first-party cookies and rewrites stay correct).

### 1. Create the project and database

1. Create a new Railway project and add **MongoDB** (or use **MongoDB Atlas** and paste `DATABASE_URL`). Prisma expects a replica set; hosted providers normally include this in the URL (`mongodb+srv://…`). The backend **skips** local `replSetInitiate` when `DATABASE_URL` starts with **`mongodb+srv:`** (see `backend/docker-entrypoint.sh`).

### 2. Backend service

1. **New service → GitHub repo** (or empty service + connect repo).
2. **Settings → Root Directory:** `backend`.
3. **Variables:**
   - **`DATABASE_URL`** → reference your Mongo plugin / Atlas URL (e.g. `${{Mongo.DATABASE_URL}}` if the database service is named `Mongo`).
   - **`AUTH_SECRET`** → same strong secret you will use on the frontend (32+ characters).
   - **`COOKIE_SECURE=true`** — session cookies require HTTPS on the public Railway URL.
   - Optional: **`SKIP_REPLICA_INIT=true`** if you use a self-hosted `mongodb://` URL that already has a replica set but is not `mongodb+srv`.

Railway injects **`PORT`**; the API listens on **`0.0.0.0`** and **`PORT`**. Health check: **`GET /health`** (includes DB ping).

Optional **`backend/railway.toml`** sets a Dockerfile deploy and health path.

### 3. Frontend service

1. **New service** from the **same repo**.
2. **Root Directory:** `frontend`.
3. **Variables:**
   - **`AUTH_SECRET`** → **must match** the backend.
   - **`BACKEND_INTERNAL_URL`** → internal API base URL for Next.js rewrites. Use **reference variables** so private DNS stays correct, for example:

     `http://${{Backend.RAILWAY_PRIVATE_DOMAIN}}:${{Backend.PORT}}`

     Replace **`Backend`** with the **exact** backend service name as shown in Railway (case-sensitive). Paste via the variable picker so Railway keeps it in sync.

4. **Docker build:** the frontend image must receive **`BACKEND_INTERNAL_URL` at build time** (see `frontend/Dockerfile` `ARG`). In the frontend service, add the **same** value under **Docker Build Arguments** / variables available at build (Railway exposes build-time vars from service settings).

5. Generate a **public domain** for the frontend service and open it in the browser. The browser only talks to Next.js; **`\/api\/\*`** is rewritten server-side to the backend.

### 4. Demo checklist

- Open the **frontend** HTTPS URL; confirm login and MFA flows.
- In Railway **Logs**, confirm **structured JSON** lines from the API (`level":"security"`) on login and logout—useful for auditing and future monitoring.
- Backend **`\/health`** should return **`database":"connected"`** when Mongo is reachable.

---

## How to run (local development, no full stack in Docker)

Use this when you want hot reload in `frontend/` and `backend/` while Mongo runs in a container or elsewhere.

### Terminal 1 — MongoDB only (example)

```bash
docker compose up -d database
```

Ensure `DATABASE_URL` matches your host port (Compose publishes Mongo on **27018** by default).

### Terminal 2 — Backend

```bash
cd backend
npm install
export AUTH_SECRET="your-32-char-minimum-secret-here!!!!"
export DATABASE_URL="mongodb://127.0.0.1:27018/library?replicaSet=rs0"
node scripts/init-replica.mjs    # first time or after wiping the volume
npx prisma db push
npx prisma db seed
npm run dev
```

API listens at **http://127.0.0.1:4000** by default.

### Terminal 3 — Frontend

```bash
cd frontend
npm install
export AUTH_SECRET="same-value-as-backend"
npm run dev
```

UI: **http://localhost:3000**. By default, Next rewrites `/api/*` to **http://127.0.0.1:4000** (see `frontend/next.config.ts`). Override with **`BACKEND_INTERNAL_URL`** if your API runs elsewhere.

---

## Demo accounts (after seed)

| Role | Email | Password |
|------|--------|----------|
| Admin | `admin@library.local` | `Demo12345!` |
| Librarian | `librarian@library.local` | `Demo12345!` |
| Member | `member@library.local` | `Demo12345!` |

Members must complete **Member desk → MFA setup** before borrowing.

---

## Publishing images to Docker Hub

Build locally, then tag and push to Docker Hub (namespace **`yashborkar`**):

```bash
docker compose build
docker tag frontend:latest yashborkar/frontend:latest
docker tag backend:latest  yashborkar/backend:latest
docker push yashborkar/frontend:latest
docker push yashborkar/backend:latest
```

Log in with `docker login` first. Use a **personal access token** instead of your account password when possible.

To run a machine using these images instead of a local build, follow [How to run from Docker Hub](#how-to-run-from-docker-hub).

---

## Production hardening (checklist)

- Use a strong **`AUTH_SECRET`**; never commit `.env`.
- Serve over HTTPS and set **`COOKIE_SECURE=true`** on the backend (and align your reverse proxy / frontend) so session cookies use the `Secure` flag.
- Treat **`User.mfaSecret`** as sensitive; this demo stores it in plaintext—encrypt at rest for real deployments.
- Enable MongoDB authentication, restrict network access, and plan backups.
- **Implemented:** rate limiting on **`/api/auth/login`**, **`/api/auth/mfa`**, and **`/api/auth/register`**; **`helmet`** on the API; **`trust proxy`** behind Railway; **`X-Request-Id`** correlation; JSON **security audit logs** (no passwords or raw session tokens); **`GET /health`** includes a MongoDB ping.

### Coursework report (PDF)

The repository includes **`project.pdf`** (generated from **`docs/project-report.md`**) covering integration, hardening, protocol-level reasoning, AI/ML security workflows, Railway/PaaS architecture, and viva-style Q&A. Regenerate after editing the markdown:

```bash
python3 -m venv .venv-pdf
.venv-pdf/bin/pip install fpdf2
.venv-pdf/bin/python scripts/generate_project_pdf.py
```
