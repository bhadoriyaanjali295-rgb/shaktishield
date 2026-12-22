# 14. Testing and QA

Run with `pytest`. Replace the email function with a fake in tests.

| No. | Test | Expected |
|---|---|---|
| 1 | Register with used email | Error |
| 2 | Wrong password | Refused |
| 3 | SOS without login | 401 |
| 4 | SOS with location | Alert saved, fake email has map link |
| 5 | SOS without location | Email still sent |
| 6 | SOS with no contacts | Clear error, call 112 |
| 7 | Email server down | Status `failed`, never "sent" |
| 8 | Open another user's contact | 404 |
| 9 | Add 6th contact | Refused |
| 10 | Empty or very long message | 400 |
| 11 | Model file missing | Checker shows error; SOS works |

## Manual checks
- Real email to your own second address (check spam)
- Android phone over HTTPS
- Location permission denied
- Internet switched off

## Model check
Keep 30 new sentences the model never saw. Record what it got wrong and show this honestly in your report.
