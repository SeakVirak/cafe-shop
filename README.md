# Cafe Shop App

A small cafe ordering system with:

- React frontend
- FastAPI backend
- SQLite database
- KHQR payment QR generation
- Telegram bot order notifications

## Project Structure

```text
cafe-shop/
  backend/
    app/
      main.py
      database.py
      khqr.py
      telegram_bot.py
    requirements.txt
    .env.example
  frontend/
    package.json
    index.html
    src/
```

## Backend Setup

```powershell
cd cafe-shop/backend
python -m venv .venv-runtime
.venv-runtime\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

In this workspace I installed backend packages into `backend/.venv-runtime` because the system Python is newer than some package wheels support.

Open API docs:

```text
http://127.0.0.1:8000/docs
```

## Frontend Setup

```powershell
cd cafe-shop/frontend
npm install
npm run dev
```

Open:

```text
http://127.0.0.1:5173
```

## Telegram Setup

1. Create a bot with BotFather.
2. Add `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID` to `backend/.env`.
3. Restart the backend.

## KHQR Setup

Set these values in `backend/.env`:

```text
KHQR_MERCHANT_ID=your_bakong_or_bank_merchant_id
KHQR_MERCHANT_NAME=YOUR CAFE
KHQR_MERCHANT_CITY=PHNOM PENH
KHQR_CURRENCY=USD
```

This starter generates a standards-style EMV QR payload locally. For production, connect your bank or Bakong provider callback/API to confirm payments automatically.
