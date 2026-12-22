# 2. Design

## Style
Calm and clear. A scared user must find the SOS button at once.

| Item | Value |
|---|---|
| Main colour | Deep purple `#4A2C6F` |
| SOS colour | Red `#D62828` (used only for emergencies) |
| Background | `#FAF8FC` |
| Text | `#1F1B24` |
| Font | System font, 16px or larger |
| Buttons | At least 48px tall |

## Pages
| Page | Content |
|---|---|
| Home | What the app does, Register, Login, 112 call button |
| Register / Login | Simple forms |
| Dashboard | Large round SOS button, message checker, links |
| Contacts | List, add, edit, delete |
| Helplines | Tap-to-call numbers (works without login) |

## SOS flow
1. Tap SOS
2. 5 second countdown with a large **Cancel** button
3. Browser asks for location
4. Server emails the contacts
5. Screen shows who was sent the email, or says clearly that it failed and to call 112

## Rules
- Never show "sent" before the server confirms it
- Use icon and text together, not colour alone
- Design for a phone screen first
