# Agent guidance

## Project

This repository is the Python/FastAPI backend for the Property Management UI. The application entry point is `app/main.py`; endpoint groups live in `app/controller/`, request and response models in `app/schema/`, database-facing models in `app/model/`, database setup in `app/db/`, and shared helpers in `app/util/`.

## Working conventions

- Keep HTTP routing and request handling in controllers, validation and API shapes in schemas, persistence operations in models, and reusable logic in utilities.
- Follow the existing FastAPI and Pydantic patterns in neighboring files. Preserve established response formats and API behavior unless the task calls for a change.
- Treat `.env` and credentials as private. Use `.env-template` for documenting required configuration; never copy secret values into source, logs, or examples.
- Keep database changes consistent with the documented structure in `app/db/README.md` and the existing MongoDB access patterns.
- Add or update focused tests under `test/` when changing behavior.
- Always use LF (`\n`) line endings in all files; never write or convert files to CRLF (`\r\n`).

## Useful commands

- Start the development server: `uvicorn app.main:app --reload`
- Run tests: `pytest`
- Install dependencies: `pip install -r requirements.txt`

Run commands from the repository root and use the project's virtual environment when available.
