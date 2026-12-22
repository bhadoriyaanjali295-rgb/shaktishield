# 10. Feature Development

## Steps for every feature
1. Write what it should do
2. Make a Git branch
3. Change database if needed
4. Write the route, then the page
5. Add a test
6. Check on a phone screen
7. Commit and merge

## Features
| Feature | Accepted when |
|---|---|
| Contacts | 6th contact is refused; users cannot see others' contacts |
| SOS | Cancel stops it; works without location and says so |
| Email | Each failed address is reported |
| AI checker | Shows label and confidence; on "distress" it suggests SOS, never sends it |
| Helplines | Tapping a number opens the phone dialer |

## Later
Check-in timer, Telegram alerts, alert history, Hindi and Gujarati screens.
The timer must run on the server, so it still works if the browser closes.
