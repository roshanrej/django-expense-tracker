# Expense Tracker

A Django-based expense tracking application with user-specific categories and ledger-style transaction management.

## Overview

- Users create and manage their own categories.
- Transactions are recorded as `CREDIT` and `DEBIT`.
- Balance is calculated dynamically from transaction aggregates.
- Debit transactions are restricted when balance is insufficient.

## Structure

- `CategoryTemplate` – Optional global category reference.
- `Category` – User-owned category (unique per user).
- `Transaction` – Ledger entry linked to user and category.

## Tech Stack

- Django
- Python
- Relational database (SQLite, PostgreSQL, MySQL, etc.)
- Django ORM
- HTML templates with inheritance

## Run Locally

```bash
git clone <repo-url>
cd expense_tracker
python -m venv .venv
.venv\Scripts\activate   # Windows
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Configure your database in `settings.py` before running.