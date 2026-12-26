# AI CFO Platform

A finance app for small businesses, in development. The aim is to keep the books in one place and let an owner ask plain questions about them, such as "How much are we owed?"

The accounting base comes first. The AI assistant is started but not connected yet.

## Where it is now

| Area | Status |
|---|---|
| Sign-up and login | Working, with hashed passwords and JWT tokens |
| Organisations | Working. A new organisation gets a default chart of accounts. |
| Accounts | The default chart of accounts can be listed |
| Customers | Create and list work in the API |
| Vendors | List works. Create returns an error and needs a fix. |
| Journal entries | The service checks that debits equal credits. The create endpoint is still to be added. |
| Invoices and payments | Tables and code exist, but they are not connected to the app |
| Dashboard figures | Code exists, but it is not connected to the app |
| AI assistant | A LangGraph router with accountant, CFO and auditor agents is written for Gemini. It is not connected to the app. |
| Web app | Builds. It has a login page, a dashboard and a page for each module. |
| Automated tests | None yet |

Last checked on 26 December 2026.

## How the assistant is designed

```mermaid
%%{init: {"theme":"neutral"}}%%
flowchart TD
    Q[Question] --> S[Supervisor picks one agent]
    S --> A[Accountant]
    S --> C[CFO]
    S --> U[Auditor]
    A --> T[Fixed set of database functions]
    C --> T
    U --> T
    T --> R[Model explains the result in plain words]
```

The model chooses from a fixed set of functions, such as revenue, unpaid invoices or total payments. It does not write SQL.

## Built with

| Layer | Technology |
|---|---|
| Web | Next.js 14, React, TypeScript |
| API | FastAPI, SQLAlchemy, Alembic, Pydantic |
| Database | PostgreSQL 17 |
| AI | LangGraph, Google Gemini |

## Run it

You need Python 3.14, [uv](https://docs.astral.sh/uv/), Node.js 20 and Docker.

```bash
git clone https://github.com/bogireddyrajaseakharreddy-coder/ai-cfo-platform-main.git
cd ai-cfo-platform-main

docker compose up -d postgres
uv sync --all-packages
```

Create `apps/api/.env`. These are the local development values from `docker-compose.yml`:

```
database_host=localhost
database_port=5432
database_name=ai_cfo
database_user=ai_cfo
database_password=ai_cfo
gemini_api_key=not-used-yet
jwt_secret_key=
```

Fill in `jwt_secret_key` with your own random value. The API will not start without one:

```bash
python3 -c "import secrets; print(secrets.token_urlsafe(48))"
```

Start the API:

```bash
cd apps/api
uv run alembic upgrade head
uv run uvicorn app.main:app --reload
```

In a second terminal, start the web app from the project folder:

```bash
npm ci
NEXT_PUBLIC_API_URL=http://localhost:8000 npm run dev
```

Open http://localhost:3000 for the app, or http://localhost:8000/docs for the API.

This is a development build. Do not use it with real financial data.

## Next steps

1. Require login on every endpoint, and limit each user to their own organisation
2. Fix vendor creation and add the journal entry endpoint
3. Connect invoices, payments and the dashboard
4. Connect the assistant
5. Add automated tests

Ideas for later, such as document upload and forecasting, are shown in the [design mockups](docs/mockups/).

## Author

Rajaseakhar Reddy Bogireddy. [GitHub](https://github.com/bogireddyrajaseakharreddy-coder) · [LinkedIn](https://www.linkedin.com/in/raja-seakhar-reddy-bogireddy-60a17b397)

## License

[MIT](LICENSE)
