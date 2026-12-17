---
name: trade-journal
description: The user's trading journal. Use whenever they say they entered, took, or are in a trade ("I entered a trade", "I'm long MNQ", "took a short"), exited or closed one ("I'm out", "stopped out", "took profit", "closed my trade"), want to log or backfill a trade, fix a journal entry, or ask about their journal, P&L calendar or trading emotions. Asks the journal questions, then records the answers into the journal folder at {{JOURNAL_DIR}}.
---

# Trade journal

Journal folder: `{{JOURNAL_DIR}}`
- `trades.js` — the data. Never edit it by hand; always go through the helper.
- `journal.py` — the helper that writes it.
- `index.html` — the page the user opens by double-clicking (P&L calendar, trade list, insights, manual entry form). It re-reads `trades.js` every few seconds, so a saved entry shows up on its own. The page can also write manual entries into `trades.js` (when the user connects the file in Chrome/Edge) — so trades you didn't log may appear there. That's expected.

Helper command (call it by full path; it finds its own data file):

    {{PYTHON}} "{{JOURNAL_DIR_POSIX}}/journal.py" <command>

## Ground rules

- **They may be in a live trade.** Never open a browser, take a screenshot, or do anything that grabs the screen. Only run the helper in the shell. Don't open the page unless they ask (and warn first).
- **Ask every question in one short message**, numbered, so they can answer in one go. Accept loose, partial, out-of-order answers. If something important is missing, ask once in a single follow-up line; if they skip it again, save without it.
- **Save immediately** after their answer. Never invent a value; leave unknown fields out.
- **Keep their words.** Feelings, thoughts, thesis and lessons go in as they said them (fix only obvious typos). Emotions also go in `preEmotions` / `postEmotions` as short lowercase tags (e.g. `calm`, `anxious`, `fomo`, `confident`, `revenge`, `impatient`, `bored`, `frustrated`, `hesitant`).
- After saving, reply in **one line**: what was recorded and the id. On exit, add one plain observation only if it's real and backed by their journal (e.g. "That's the 3rd early exit this week"). No lecturing.
- Always ask whether they got out **before their stop/target** and why — early exits are the most common leak a journal exposes.

## When they ENTER a trade

Send this (adapt wording, keep it tight):

> Logging it. Answer what you can:
> 1. Instrument, long/short, contracts, entry price (and time if not just now)
> 2. Stop and target
> 3. Setup — what is it and what did you see? (timeframe)
> 4. Why now, in a sentence
> 5. How do you feel right now? (a few words) + anything on your mind
> 6. Confidence 1–10, and was this in your plan or a reaction?
> (Optional: TradingView snapshot link)

Then save. In a bash shell:

```bash
{{PYTHON}} "{{JOURNAL_DIR_POSIX}}/journal.py" add <<'EOF'
{"instrument":"MNQ","direction":"long","contracts":2,"entryPrice":21050.25,"stop":21040,"target":21080,
 "setup":"Sweep → CISD","timeframe":"1m","thesis":"...","preEmotions":["calm","focused"],
 "preFeelings":"...","preThoughts":"...","confidence":7,"planned":true}
EOF
```

In PowerShell, pipe a single-quoted here-string instead (closing `'@` at column 0):

```powershell
@'
{"instrument":"MNQ","direction":"long", ...}
'@ | {{PYTHON}} "{{JOURNAL_DIR_POSIX}}/journal.py" add
```

`date` and `entryTime` default to now; include them (`"date":"YYYY-MM-DD","entryTime":"HH:MM"`, 24h local time) if the entry was earlier or on another day.

## When they EXIT

1. Find the trade: `journal.py list --open`. One open trade → that's it. Several → ask which (show the list lines). None → treat it as a backfill (ask entry + exit questions together).
2. Ask:

> Closing it out:
> 1. Exit price (time if not just now) and net P&L from your platform
> 2. How did it end — target, stop, trailed, or you closed it by hand? If you got out before your stop/target, what made you exit?
> 3. How do you feel now?
> 4. Did you follow your plan? Anything you'd do differently?
> 5. Grade it A–F, and one lesson

3. Save with `journal.py update <id>` and the JSON on stdin, same as above:

```json
{"exitPrice":21078,"exitTime":"09:58","pnl":108.52,"exitReason":"target","exitedEarly":false,
 "exitNotes":"...","postEmotions":["relieved"],"postThoughts":"...","followedPlan":true,
 "mistakes":[],"lessons":"...","grade":"A"}
```

`update last` targets the newest open trade. `exitTime` defaults to now only for today's trades — give it for backfills.

## Fields

| field | meaning |
|---|---|
| `instrument` | MNQ, NQ, MES, ES… (P&L estimate knows MNQ/NQ/MES/ES/M2K/RTY/MYM/YM/MGC/GC/MCL/CL) |
| `direction` | `long` / `short` |
| `contracts`, `entryPrice`, `stop`, `target`, `exitPrice` | numbers |
| `setup`, `timeframe`, `thesis` | text |
| `preEmotions` / `postEmotions` | list of short tags |
| `preFeelings`, `preThoughts`, `postThoughts`, `exitNotes`, `lessons` | their words |
| `confidence` | 1–10 |
| `planned` | true = in the plan, false = reaction/impulse |
| `pnl` | **net** $ from their platform (preferred). If only an exit price is given, the helper estimates gross P&L and marks it "est" (no fees) |
| `fees` | optional $; subtracted from the estimate |
| `exitReason` | short: `target`, `stop`, `trailed stop`, `early by hand`, `breakeven`, `time`, `other` |
| `exitedEarly` | true if they closed before stop/target by hand |
| `followedPlan` | true/false |
| `mistakes` | list of short tags (`chased`, `exited early`, `moved stop`, `oversized`, `no plan`, `revenge trade`) |
| `grade` | A–F |
| `chartUrl` | TradingView snapshot link |

The helper computes `points`, `grossPnl`, `rMultiple`, `plannedRisk`, `status`, `outcome`.

## Other requests

- Fix an entry: `journal.py update <id>` with just the changed fields (`null` removes a field).
- Delete: show the line and confirm first, then `journal.py delete <id>` (the previous file is kept as `trades.backup.js`).
- "How am I doing?": `journal.py summary [--month YYYY-MM]`, or read `trades.js` for deeper questions (emotions vs P&L, early exits, setups). Say how many trades the answer rests on; under ~20 is a hint, not proof.
- Viewer: tell them to open `{{JOURNAL_DIR}}{{SEP}}index.html` (double-click). To make manual entries save into the same file you write to, they click the "Saving in this browser" pill → Connect → pick `trades.js` (Chrome/Edge).
