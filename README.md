# airbnb-guest-triage-agent
AI-powered guest message triage and safety escalation system

## Backend foundation

This milestone provides a FastAPI API with a **fictional, in-memory demo booking
repository**. It does not connect to Airbnb or any real booking database. Demo
booking IDs (`DEMO-1001`, `DEMO-1002`, and `DEMO-1003`) are the only IDs accepted.

The message endpoint checks that the booking exists and classifies its message
using local rules. It returns a receipt and the triage result, but does not store
messages, automatically reply to guests, contact support, or modify booking or
payment information. No AI API or external service is used.

### Requirements

- Python 3.10 or later

### Set up and run (Windows PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

The API is available at <http://127.0.0.1:8000>. Interactive API documentation
is at <http://127.0.0.1:8000/docs>.

### Endpoints

- `GET /health` returns `{"status":"ok"}`.
- `POST /v1/messages` accepts a JSON body with a known `booking_id` and a
  non-empty `message` (up to 4,000 characters).

Example:

```powershell
Invoke-RestMethod -Method Post `
  -Uri http://127.0.0.1:8000/v1/messages `
  -ContentType "application/json" `
  -Body '{"booking_id":"DEMO-1001","message":"Could you share check-in details?"}'
```

Unknown booking IDs return `404`; invalid request bodies return `422`. A
successful request returns `202 Accepted` with the booking ID, receipt status,
triage category, human-review flag, and reason.

### Run tests

```powershell
python -m pytest
```

### Dataset evaluation

`data/guest_messages.csv` contains the 50-message sample with only the message
ID, message body, language, expected triage label, human-review expectation,
and a short reason. Labels follow the sample review: explicit safety concerns
are `safety_concern`, uncertain or credential-related messages are `unclear`,
and the rest are `routine_candidate`. The dataset evaluation runs
`classify_message()` against every row and checks both the category and
human-review flag:

```powershell
python -m pytest tests/test_dataset.py
```

These are rule-based labels for a small sample, not a comprehensive safety
benchmark. Phrase matching can miss new wording, and multilingual coverage is
limited to the specific phrases implemented from this dataset; it is not
general language understanding. A `routine_candidate` result is not permission
to disclose access credentials or make booking changes automatically.
