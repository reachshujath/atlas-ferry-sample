# Room Relay 1.0

Check a one-day conference schedule before sending it to speakers. Room Relay flags double bookings and shows where a person needs more time to move between rooms. It uses your own directional travel estimates. No account, network access or extra packages required.

## Try it in a minute

Open [room_relay.py](room_relay.py), choose **Download raw file** and open a terminal in that folder. Use Python 3.9 or newer. On Windows you can replace `python` with `py -3`. On macOS or Linux try `python3`.

```sh
python room_relay.py --demo
```

Expect four findings. Studio and Chair are both booked twice for five minutes. Guest has four minutes for a seven-minute walk to Studio. The walk back to Hall has no estimate.

## Check your event

Save these examples as two plain UTF-8 CSV files, then replace the sample rows. Keep both headers exactly as shown.

**agenda.csv**

```csv
session,start,end,room,speakers
Opening,09:00,09:30,Hall,Host|Guest
Panel,09:34,10:00,Studio,Guest|Chair
QandA,09:55,10:10,Studio,Chair
Closing,10:10,10:25,Hall,Guest
```

**routes.csv**

```csv
from,to,minutes
Hall,Studio,7
```

```sh
python room_relay.py agenda.csv routes.csv
```

Try moving Panel to 09:37 and QandA to 10:00, keeping the original end times. Add the line `Studio,Hall,10` to routes.csv if the return trip takes ten minutes. The corrected example gives zero findings. Check that shortened sessions still have enough speaking time.

## Rules and limits

- Use one calendar day in one local time zone. Times run from 00:00 to 23:59, with end strictly after start. Sessions touching at an endpoint do not overlap.
- Give each session a unique ID and each person a consistent, case-sensitive identifier. List panelists, moderators or crew with a vertical bar between IDs. Use at least one person per session. Quote a CSV field containing a comma.
- Enter each directed route once, in whole minutes from 0 to 1440. Include any setup margin in the time. Reverse trips need their own entry. Unknown routes are flagged. No indirect route is inferred. Same-room transitions need no travel.
- Review every room and speaker overlap first. Nested sessions are compared pairwise. For a group of overlapping commitments the travel check uses the last-finishing session and the next group’s first start. Resolve conflicts and rerun because the actual route may change.
- This is a timetable check. It does not calculate walking distances, optimize assignments or check room capacity. Use trusted files. Processing stops above 10,000 findings.

Add `--json` for structured output. Exit status 0 means no findings, 1 means review needed and 2 means invalid input. The program leaves both files unchanged.

Free for personal and commercial use. AI-assisted development.
