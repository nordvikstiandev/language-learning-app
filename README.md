# Language Learning App

A full-stack flashcard app for learning Japanese, built around **FSRS**, the modern
spaced repetition algorithm also available in Anki. It schedules each card for review
just before you're likely to forget it.

> **Status:** in active development. The backend API (accounts, decks, cards and FSRS
> reviews) is complete and tested. The React frontend is next.

## Why I'm building it

I'm learning Japanese myself. Most language apps I've tried either turn into a chore,
or are so easy that you never really learn anything, and the features that do work
are often behind a paywall. This app is built around what has actually worked for me:
spaced repetition flashcards with a scheduler that adapts to how well you remember
each card. I use it for my own studying.

## Features

### Done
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
- React frontend for studying and browsing decks
- Default Japanese starter decks
- Hiragana and katakana practice
- Kanji practice for the ~2,000 most important characters
- Custom decks for each user
- Per-deck and account settings (desired retention, daily limits)
- Personalised FSRS parameters using the FSRS optimizer
- AWS deployment with Terraform

## Tech stack

| Area | Technologies |
|---|---|
| Frontend | React 19, TypeScript, Tailwind CSS, Vite |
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
| API docs (Swagger) | http://localhost:8000/docs |
| Frontend | http://localhost:5173 |

To generate a `SECRET_KEY`, run:
`python3 -c "import secrets; print(secrets.token_hex(32))"`

### Running the tests

```bash
docker compose exec backend pytest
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
frontend/           # React + TypeScript (in progress)
docker-compose.yml
```
