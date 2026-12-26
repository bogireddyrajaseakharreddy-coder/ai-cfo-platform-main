# AI CFO Platform

[![CI](https://github.com/bogireddyrajaseakharreddy-coder/ai-cfo-platform-main/actions/workflows/ci.yml/badge.svg)](https://github.com/bogireddyrajaseakharreddy-coder/ai-cfo-platform-main/actions/workflows/ci.yml)

A finance app for small businesses. It keeps customers, invoices, payments and the books in one place, and has an assistant for plain questions such as "How much are we owed?"

This is a portfolio prototype. Do not use it with real financial data.

![Dashboard with cash, sales, payments received, money owed and overdue, above a list of unpaid invoices](docs/screenshots/dashboard.png)

## What it does

- **Invoices:** draft, issue, take full or part payments, and cancel. The API works out every total.
- **Books that balance:** issuing an invoice or taking a payment adds the double entry by itself. An entry where debits and credits differ is refused.
- **Nothing is erased:** a mistake is corrected with a reversing entry, so the history stays complete.
- **Separate businesses:** each organisation's records are visible only to its members, and a viewer can read but not change them.
- **Assistant:** answers from the organisation's own figures. It can read three reports and cannot change anything.

| Invoices | Journal |
|---|---|
| ![Invoice list with draft, partially paid and overdue invoices](docs/screenshots/invoices.png) | ![Journal with the debit and credit lines for each invoice and payment](docs/screenshots/journal.png) |

## Run it

With [Docker](https://www.docker.com/products/docker-desktop/) installed:

```bash
git clone https://github.com/bogireddyrajaseakharreddy-coder/ai-cfo-platform-main.git
cd ai-cfo-platform-main
echo "JWT_SECRET_KEY=$(openssl rand -hex 32)" > .env
docker compose up --build
```

Open http://localhost:3000 and create an account.

To turn on the assistant, add `GEMINI_API_KEY=your-key` to `.env` and start the app again. The figures behind each answer are then sent to Google Gemini. Never commit `.env`.

## How it works

```mermaid
%%{init: {"theme":"neutral"}}%%
flowchart TD
    W[Web app: Next.js] --> A[API: FastAPI]
    A --> C[Check login and organisation]
    C --> R[Invoices, payments and other records]
    R --> L[Ledger]
    C --> S[Assistant: LangGraph]
    S --> T[Three read-only reports]
    R --> D[(PostgreSQL)]
    L --> D
    T --> D
```

Some choices worth knowing:

- **One access check.** Every data endpoint uses the same class, and a test tries each one without a login. A record from another organisation looks the same as one that does not exist.
- **No double payments.** The invoice row is locked while a payment is saved, so two payments cannot use the same balance.
- **The model never picks the organisation.** It chooses a report by name. The organisation comes from the signed-in request.

## Tests

51 API tests run on GitHub after every push, against a real PostgreSQL database. They cover access between organisations, rounding, part payments, cancellations and the ledger. A second job builds the Docker images, starts the whole app and signs up through it.

To run them yourself you need Python 3.14, [uv](https://docs.astral.sh/uv/) and a database whose name ends in `_test`. The settings are in [ci.yml](.github/workflows/ci.yml).

## Not done yet

- The assistant is tested with a stand-in model, not with Gemini itself
- Vendor bills and expenses
- Inviting other people to an organisation
- Password reset, and limits on repeated login attempts
- A currency setting. Amounts are shown without a symbol.

## Built with

Next.js 15, React 19, TypeScript, FastAPI, SQLAlchemy, Alembic, PostgreSQL 17, LangGraph and Docker.

## Author

Rajaseakhar Reddy Bogireddy. [GitHub](https://github.com/bogireddyrajaseakharreddy-coder) · [LinkedIn](https://www.linkedin.com/in/raja-seakhar-reddy-bogireddy-60a17b397)

## License

[MIT](LICENSE)
