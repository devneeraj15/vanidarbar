# VaaniDarbar

Blabber casual, messy English into a mic. Hear it come back as a Lucknowi Nawab, Ghalib, Kabir, Tukaram, a Puneri uncle or a Peshwa's court, in Urdu, Hindi or Marathi.

Speech to text, writing, and the Hindi and Marathi voices run on [Sarvam](https://docs.sarvam.ai).

## Set up

You need Python 3.10+, Node 22+ and a Sarvam API key.

Backend, in Windows PowerShell:

```powershell
cd backend
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
copy .env.example .env   # then put your key in .env
.venv\Scripts\python first_call.py   # optional: one small call to check the key
```

On macOS or Linux, use `cp` and `.venv/bin/python` instead.

Frontend:

```powershell
cd frontend
npm install
```

## Run

In two terminals:

```powershell
cd backend
.venv\Scripts\python -m uvicorn main:app --port 8000
```

```powershell
cd frontend
npm run dev
```

Open http://localhost:5173. Hold the mic and talk (29 seconds at most), or type.

## Check

```powershell
curl.exe http://localhost:8000/health
cd backend; .venv\Scripts\python -m pip install pytest; .venv\Scripts\python -m pytest -q
cd frontend; npm run build
```

## Deploy

`vercel.json` runs the frontend and the backend as one Vercel project. Every push to `main` deploys.

1. In Supabase, run `supabase/migrations/20261225000000_usage_limits.sql`. Then store the SHA-256 of your `LIMIT_SECRET`: `insert into private.limiter (secret_sha256) values ('...');`
2. In Vercel, add `SARVAM_API_KEY`, `SUPABASE_URL`, `SUPABASE_KEY` and `LIMIT_SECRET` as environment variables. See `backend/.env.example`.

Each visitor (by IP address, stored only as a hash) gets 20 requests per 10 minutes, and the whole site gets 500 a day. Change both in the `private.limiter` table. If Supabase is down, the backend counts in memory instead, which is looser. Someone with many IP addresses can still use up the daily 500.

## How it works

| Step | Uses |
| --- | --- |
| Speech to text | Sarvam `saaras:v4`, `en-IN` |
| Writing | Sarvam `sarvam-105b` with a strict JSON schema. It writes several drafts, code checks rhyme, metre and script, and the best one is kept. |
| Hindi and Marathi voices | Sarvam `bulbul:v4-flash` |
| Urdu voice | Sarvam `bulbul:v4-flash` by default. It has no Urdu, so a Hindi voice reads the Urdu from Devanagari. The toggle switches to `edge-tts`, a native Urdu voice that sounds flatter. |

| Endpoint | Body |
| --- | --- |
| `GET /health` | |
| `POST /api/transform-text` | JSON: `text`, `language`, `style`, optional `urdu_engine` (`edge` or `sarvam`) |
| `POST /api/transform-audio` | Form: `file`, `language`, `style`, optional `urdu_engine` |
| `POST /api/speak` | JSON: a finished piece to say again, for the voice toggle and history |

Styles: `urdu` has `nawab`, `ghalib`, `roast`; `hindi` has `doha`, `rajdarbar`; `marathi` has `abhanga`, `puneri`, `darbar_mr`. Edit them in `backend/personas.py`.

## Known limits

- `sarvam-105b` writes prose styles well enough, but its verse (doha, sher, abhanga) often uses odd or invented words. Setting `SARVAM_CHAT_MODEL=deepseekv4.1-flash-1214` in `backend/.env` uses a DeepSeek model that Sarvam also hosts, on the same key. Its verse is clearer, and takes about 10 to 30 seconds.
- `edge-tts` is an unofficial client for Microsoft's voices and can stop working without notice. The Sarvam voice does not depend on it.
- Verse sends several requests at once, so many transforms in a minute can hit Sarvam's rate limit.
