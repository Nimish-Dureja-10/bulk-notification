
# Bulk Notification

## Install with uv

```bash
uv venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
uv pip install -r requirements.txt
```

Copy `.env.example` to `.env`, fill credentials, then:

```bash
python main.py
```

Note: Update `TURN_BASE_URL` to your Turn.io messages endpoint according to your account configuration.


To run the app
.venv/scripts/activate

uvicorn server:app --port 8000 --reload