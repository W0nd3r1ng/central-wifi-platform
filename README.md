# Central WiFi Management Platform

Centralized, multi-vendor WiFi management backend and dashboard.

## Stack

- FastAPI, HTTPX, Pydantic, SQLAlchemy, Alembic
- PostgreSQL in production; SQLite is supported for local development
- React, Vite, Tailwind CSS
- JWT authentication and organization/role authorization

## Run the backend

```bash
cd backend
python3.12 -m venv .venv
.venv/bin/pip install -r requirements.txt
cp .env.example .env
.venv/bin/alembic upgrade head
.venv/bin/uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Set `DATABASE_URL`, `JWT_SECRET`, and `CREDENTIAL_ENCRYPTION_KEY` before production use. Generate a Fernet key with:

```bash
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```

Set optional bootstrap variables to create the initial platform administrator.

## Run the frontend

```bash
cd frontend
npm install
npm run dev
```

The Vite development server proxies `/api` to `127.0.0.1:8000`.

## Tests

```bash
cd backend
.venv/bin/python -m unittest discover -s tests -v
cd ../frontend
npm run lint
npm run build
```

## Vendor status

- Omada: live site, device, client, health and legacy routes are implemented.
- UniFi, MikroTik and OpenWrt: capability reports are explicit, but live adapter implementation is not verified and is not fabricated.
