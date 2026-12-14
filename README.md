# pcdv — Discipleship Management

Internal tool for tracking discipleship groups and downline networks within a church. Serves as the source of truth for who is discipling whom, what groups exist, and how networks are structured.

## Table of Contents

- [Features](#features)
- [Tech Stack](#tech-stack)
- [Getting Started](#getting-started)
  - [Prerequisites](#prerequisites)
  - [Installation](#installation)
  - [Running locally](#running-locally)
- [Project Structure](#project-structure)
- [Key Models](#key-models)
- [Contributing](#contributing)

---

## Features

- Track **People** and their discipleship relationships (who discipled whom)
- Manage **Discipleship Groups** — small groups with a leader and members
- Organise groups into **Networks** — downline trees headed by a senior leader
- Record group **membership history** — join dates, leave dates, roles
- Full **Django Admin** interface for all CRUD operations

---

## Tech Stack

- **Backend:** Python / Django 5
- **Database:** PostgreSQL (production), SQLite (local development)
- **Environment:** python-decouple + dj-database-url

---

## Getting Started

### Prerequisites

- Python 3.11+
- pip
- (Optional for local dev) PostgreSQL — SQLite works out of the box

### Installation

```bash
# 1. Clone the repository
git clone https://github.com/bobrementizo/pcdv.git
cd pcdv

# 2. Create and activate a virtual environment
python3 -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Set up environment variables
cp .env.example .env
# Edit .env and set SECRET_KEY to a long random string
```

### Running locally

```bash
# Run database migrations (uses SQLite by default)
make migrate

# Create an admin user
make superuser

# Start the development server
make run
# -> http://127.0.0.1:8000/admin/
```

Available `make` targets:

| Command | Description |
|---|---|
| `make run` | Start dev server |
| `make migrate` | Generate and apply migrations |
| `make superuser` | Create a superuser account |
| `make shell` | Open Django shell |
| `make test` | Run test suite |

---

## Project Structure

```
pcdv/
├── config/                  # Django project: settings, urls, wsgi/asgi
│   └── settings/
│       ├── base.py          # Shared settings
│       ├── local.py         # Local dev (SQLite default, DEBUG=True)
│       └── production.py    # Production (Postgres, security headers)
├── members/                 # App: People and discipleship tree
│   ├── models.py            # Person model (adjacency list tree)
│   └── admin.py
├── groups/                  # App: Groups and Networks
│   ├── models.py            # Network, DiscipleshipGroup, GroupMembership
│   └── admin.py
├── manage.py
├── requirements.txt
├── Makefile
└── .env.example
```

---

## Key Models

### `Person` (members app)
Represents a church member or attendee. Discipleship relationships are stored as an adjacency list — each `Person` has an optional `discipled_by` foreign key pointing to another `Person`.

### `Network` (groups app)
A downline network headed by one person. Contains multiple discipleship groups.

### `DiscipleshipGroup` (groups app)
A small group with one leader and multiple members. Optionally belongs to a Network.

### `GroupMembership` (groups app)
Join table between `Person` and `DiscipleshipGroup`. Tracks role, join date, and leave date per membership — preserves history when someone leaves and rejoins.

---

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/your-feature`)
3. Commit your changes
4. Push to your branch and open a Pull Request
