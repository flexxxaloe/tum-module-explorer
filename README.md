# TUM Modules Picker

Browse modules for the Master's in Informatics at the Technical University of Munich (TUM). Use the catalog to filter courses by semester, category, ECTS, or title, or describe what you want to learn in AI Search to get course recommendations.

[Live demo](https://tum-module-explorer.vercel.app)

## Features

- Browse Practical Courses, Seminars, Electives, Support Electives, and Theory Modules.
- Switch between winter semester 2026/27 (`26W`) and summer semester 2027 (`27S`). The catalog defaults to winter and shows modules with an offering in the selected semester.
- Browse 20 modules per page and keep your filters and page when returning from module details.
- Read course content, prerequisites, learning objectives, and registration information, and open the original course page on TUMonline.
- Describe your interests in AI Search and get recommendations with a short explanation in the language of your query. For example, try “I want to learn how to build reliable distributed systems.”
- Save courses from the catalog, a module page, or AI Search. My Courses shows your saved modules and total ECTS. The list is stored in your browser and requires no account.

## How it works

### Course catalog

The SvelteKit app reads the catalog from PostgreSQL through Drizzle ORM. A password-protected sync traverses the public TUMonline curriculum, parses it with Cheerio, and fetches additional course details from the TUMonline API. The database stores one row per module for the academic year and a separate offering for each semester in which the module is available.

### AI Search

The AI Search page at `/ai-search` sends queries to SvelteKit's `POST /api/ai-search` route, which forwards them to `POST /search` on a separate Python/FastAPI service in `ai-service/`. Both services use the same PostgreSQL database.

1. During indexing, Gemini turns course information such as titles, descriptions, and learning objectives into 768-dimensional embeddings. PostgreSQL stores them in `course_embeddings` using pgvector.
2. At search time, Gemini embeds the query and pgvector retrieves up to 20 courses by cosine distance. This search covers all indexed courses across semesters.
3. The service passes the query and candidate course details to Gemini to select up to five recommendations and explain each match. It adds the catalog details and returns the results to the web app.

## Local setup

Use Node.js 24, npm, and Docker with Docker Compose. To run AI Search, also install Python 3.12 and obtain a Gemini API key.

### 1. Start the database and web app

Copy [`.env.example`](.env.example) to `.env` in the project root and fill in the variables below.

- `DB_USERNAME`, `DB_PASSWORD`, and `DB_NAME` set the local PostgreSQL credentials and database name.
- `DATABASE_URL` is the connection string for that database. Use the same credentials as Docker Compose.
- `SYNC_SECRET` is the password you enter on the admin page to import or refresh courses.
- `AI_SERVICE_URL` is required for AI Search. Set it to `http://127.0.0.1:8000` for local development.

Run these commands from the project root. Docker Compose starts PostgreSQL with pgvector available, and the Drizzle migrations enable the extension and create the tables.

```sh
docker compose up -d postgres
npm ci
npx drizzle-kit migrate
npm run dev
```

Open the URL Vite prints, usually `http://localhost:5173`. On a fresh database, visit `/admin`, enter your `SYNC_SECRET`, and wait for the TUMonline import to finish.

### 2. Start the AI Search service

Create `ai-service/.env` with the same `DATABASE_URL` as the web app and your Gemini API key.

```dotenv
DATABASE_URL=postgresql://app:your_password@localhost:5432/tum_courses
GEMINI_API_KEY=your_gemini_api_key
```

Open a second terminal in the project root and run the commands for your platform.

**macOS or Linux**

```sh
cd ai-service
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m uvicorn app.main:app --reload
```

**Windows PowerShell**

```powershell
cd ai-service
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

FastAPI runs at `http://127.0.0.1:8000`. Use `GET /health` to check that the service responds and `GET /db-test` to check its database connection and see the course count.

### 3. Index courses and try AI Search

After the import through `/admin` completes, open `http://127.0.0.1:8000/docs` and execute `POST /index-all`. The service creates embeddings for courses that do not yet have one. Once indexing finishes, open `/ai-search` in the web app and try a query.

Run `POST /index-all` again after future imports to index newly added courses. To regenerate an existing embedding after a course description changes, submit the current course data to `POST /index` using the request schema in `/docs`.

## Deployment

The web app is hosted on Vercel and uses Neon PostgreSQL. To enable AI Search in a deployment, run the FastAPI service separately and set `AI_SERVICE_URL` in the web app's server environment to the service URL. Set `DATABASE_URL` for both services to the same database and provide `GEMINI_API_KEY` to the FastAPI service. Apply the Drizzle migrations to the shared database, then import and index the courses as in local setup.

## Project structure

- [`src/routes/`](src/routes/) contains the catalog, module details, My Courses, admin sync, and AI Search UI and API routes.
- [`src/lib/server/`](src/lib/server/) contains the TUMonline integration, catalog synchronization, and Drizzle schema.
- [`ai-service/app/`](ai-service/app/) contains the FastAPI endpoints, indexing, vector retrieval, and Gemini integration.
- [`drizzle/`](drizzle/) contains the SQL migrations for the catalog and course embeddings.
- [`docker-compose.yml`](docker-compose.yml) defines the local PostgreSQL service with pgvector.
