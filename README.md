# Language Learning App

A full-stack app for learning Japanese. It combines kana practice in the browser with
flashcards scheduled by **FSRS**, the modern spaced repetition algorithm also available
in Anki, which schedules each card for review just before you're likely to forget it.

> **Status:** in active development.
> - **Working now:** hiragana and katakana practice in the web app, and the complete,
>   tested backend API (accounts, decks, cards and FSRS reviews).
> - **Next:** the flashcard and kanji screens, which connect the web app to the API.

## Why I'm building it

I'm learning Japanese myself. Most language apps I've tried either turn into a chore,
or are so easy that you never really learn anything, and the features that do work
are often behind a paywall. This app is built around what has actually worked for me:
spaced repetition flashcards with a scheduler that adapts to how well you remember
each card. I use it for my own studying.

## Features

### Done: web app
- **Hiragana and katakana practice.** Choose the groups to practice (main kana,
  dakuten, combinations, or all), with a chart of the selected characters and their
  romaji. Characters come one at a time in random order and you type the romaji.
  Alternative spellings are accepted (shi/si, tsu/tu, ji/zi and so on). Correct
  answers move on automatically; wrong ones show the answer.
- **Practice summary.** Score, the kana you missed, and a "Practice missed only"
  round to drill exactly those.
- **Responsive layout.** A sidebar on desktop becomes a bottom tab bar on phones.
- **Light and dark mode,** following the system setting or chosen manually.

### Done: backend API
- **FSRS spaced repetition.** Reviews are scheduled with the open-source
  [FSRS](https://github.com/open-spaced-repetition/py-fsrs) algorithm, aiming for
  90% recall. Progress is tracked per user, so everyone can study the same shared decks.
- **Study queue.** Due cards come first (most overdue first), followed by a daily
  batch of new cards in deck order. Short learning steps bring a new card back
  within the same session.
- **Accounts.** Registration and login with Argon2 password hashing and JWT authentication.
- **Decks and cards.** A full CRUD API. Cards support furigana, audio and four card
  types: vocabulary, reading, listening and sentence.
- **Tested.** 69 pytest tests that run against a separate PostgreSQL test database.

### Planned
- Flashcard screens in the web app: login, deck list and review sessions
- Default Japanese starter decks
- Kanji practice for the ~2,000 most important characters
- Custom decks for each user
- Per-deck and account settings (desired retention, daily limits)
- Personalised FSRS parameters using the FSRS optimizer
- AWS deployment with Terraform

## Tech stack

| Area | Technologies |
|---|---|
| Frontend | React 19, TypeScript, Vite, Tailwind CSS v4, shadcn/ui, React Router |
| Backend | Python 3.12, FastAPI, SQLAlchemy 2.0, Pydantic v2 |
| Database | PostgreSQL 16, Alembic migrations |
| Auth | JWT (PyJWT), Argon2 password hashing (pwdlib) |
| Scheduling | FSRS (`fsrs` Python library) |
| Testing | pytest |
| Development | Docker Compose |
| Infrastructure (planned) | AWS, Terraform |

## How reviews work

Decks are shared, but every user has their own progress on every card:

- **`user_card_states`** holds each user's current FSRS state for each card:
  stability, difficulty and the next due date. Finding the cards due today is a
  single indexed query.
- **`review_logs`** is an append-only history of every review. It's also exactly
  the data the FSRS optimizer needs to personalise scheduling later.

When a user rates a card (Again, Hard, Good or Easy), the API runs FSRS, updates the
card's state and writes the log row in a single transaction.

## Getting started

**Prerequisites:** Docker with Docker Compose.

```bash
git clone https://github.com/nordvikstiandev/language-learning-app.git
cd language-learning-app
cp .env.example .env    # then set DB_PASSWORD and SECRET_KEY
docker compose up -d --build
docker compose exec backend alembic upgrade head
```

| Service | URL |
|---|---|
| Web app (kana practice) | http://localhost:5173 |
| API docs (Swagger) | http://localhost:8000/docs |

To generate a `SECRET_KEY`, run:
`python3 -c "import secrets; print(secrets.token_hex(32))"`

### Common commands

A `Makefile` wraps the usual Docker, Alembic and test commands. Run `make` to list them all.

| Command | What it does |
|---|---|
| `make up` / `make down` | Start or stop all services |
| `make build` | Rebuild images after changing dependencies |
| `make logs s=backend` | Follow the logs of one service |
| `make migrate` | Apply database migrations |
| `make migration m="..."` | Generate a migration from model changes |
| `make test` | Run the backend tests |
| `make psql` | Open a database prompt |

### Running the tests

```bash
make test
```

The tests use a separate `db_test` database, which is created automatically, so
your development data is never touched.

## API overview

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/users/register` | Create an account |
| `POST` | `/users/login` | Log in and receive a JWT |
| `GET` | `/users/me` | The logged-in user |
| `GET` `POST` | `/decks/` | List or create decks |
| `GET` `PATCH` `DELETE` | `/decks/{id}` | Get, update or delete a deck |
| `GET` `POST` | `/decks/{id}/cards` | List a deck's cards, or add one |
| `GET` `PATCH` `DELETE` | `/cards/{id}` | Get, update or delete a card |
| `GET` | `/review/queue` | Due and new cards for the logged-in user |
| `POST` | `/review/` | Submit a rating and get the card's next due date |

The full interactive documentation is at `/docs` when the app is running.

## Project structure

```
backend/
├── app/
│   ├── core/       # settings, password hashing, JWT, auth dependency
│   ├── db/         # database engine and session
│   ├── models/     # SQLAlchemy tables
│   ├── schemas/    # Pydantic request and response models
│   ├── routers/    # API endpoints
│   └── services/   # FSRS scheduling
├── alembic/        # database migrations
└── tests/          # pytest suite
frontend/
└── src/
    ├── components/
    │   ├── kana/   # kana practice: setup, session and summary screens
    │   ├── layout/ # top bar, sidebar and bottom tabs
    │   └── ui/     # shadcn/ui components
    ├── data/       # kana characters and accepted romaji
    ├── lib/        # navigation, shuffle and answer checking
    └── pages/      # one component per route
docker-compose.yml
Makefile            # shortcuts for common commands
```
