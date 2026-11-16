# Project Nest

A product-inspired, full-stack portfolio and project showcase. Visitors browse public work, registered users can contact the creator after signing in, and an admin can publish projects and manage messages.

## Stack
Vue 3, Vue Router, Pinia, Tailwind CSS v4, Vite; Flask, Flask-SQLAlchemy, PyJWT; PostgreSQL on Neon (SQLite fallback for local testing).

## Quick start

**Backend**
```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
flask --app app:create_app run --debug
```
Flask uses an SQLite file locally when `DATABASE_URL` is unset. For Neon, set `DATABASE_URL` to its pooled PostgreSQL connection string and provide a strong `SECRET_KEY`. The code will also accept legacy `postgres://` URLs.

To create an administrator (never through public signup):
```bash
cd backend
flask --app app:create_app create-admin
```

**Frontend**
```bash
cd frontend
npm install
cp .env.example .env
npm run dev
```
The Vite dev proxy forwards `/api` to Flask on port 5000. For production set `VITE_API_URL` to the deployed Flask origin (without a trailing slash). For Cloudflare Pages, set **root directory** to `frontend`, **build command** to `npm run build`, and **output directory** to `dist`.

## Navigation and access
- Public: `/`, `/projects`, `/about`
- Guests: `/login`, `/register`
- Authenticated: `/dashboard`, `/contact`
- Admin only: `/admin`

Public Contact navigation redirects guests to sign in. After signing in, visitors land on the dashboard and can open their categorized contact form. No contact form is shown on the homepage. The site automatically follows the operating system's light/dark preference and deliberately has no theme toggle.

## API
`GET /api/health`, `GET /api/projects`, `POST /api/auth/register`, `POST /api/auth/login`, `GET /api/auth/me`. Signed-in: `GET/POST /api/messages`. Admin: `POST/PUT/DELETE /api/projects/<id>` (POST at `/api/projects`), `GET /api/messages` (all), `PATCH /api/messages/<id>` (mark read).

## Deployment and security
- Deploy the frontend to Cloudflare Pages and Flask separately to a Python backend platform. GitHub commits do not deploy automatically until hosting is configured.
- Neon is free within its current usage allowances; verify limits before launch.
- Never commit live secrets. Set `SECRET_KEY`, `DATABASE_URL`, and `FRONTEND_ORIGINS` as secret env vars on the backend host; set `VITE_API_URL` in Pages.
- Public registration always receives a `user` role; authorization is verified on the server. Admin accounts are created only via a CLI command.
- Browser tokens are stored in localStorage for the academic MVP. Before production use HttpOnly cookies with CSRF protection, email verification, migrations, and API rate limits. Auto-creating tables is for initial prototyping only.
- Example project cards shown when the database is empty are labeled as design placeholders, not presented as actual completed work.

## Inspiration research (original implementation, not copied)
The design takes cues from live-site collections: [Screenrove landing-page gallery](https://screenrove.com/landing-pages) (334 captured SaaS pages; 48 exposed in its static index), [Colorlib developer portfolios](https://colorlib.com/wp/developer-portfolios/) (21 examples), [Hostinger portfolio examples](https://www.hostinger.com/tutorials/web-developer-portfolio/) (25 examples), and the [OpenClaw homepage](https://openclaw.ai/). Inspired decisions: short product-like statement, subtle line grid, project-first proof, ample whitespace, restrained motion, system theme support and clear dashboard states. We have not individually audited 50–60 independent live sites; the linked collections provide a wide comparative reference.

## Tests
```bash
cd backend
pip install -r requirements.txt
python -m unittest discover -s tests -v
```
