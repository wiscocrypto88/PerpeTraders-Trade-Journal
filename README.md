# Trading Journal

A private trading journal that runs on your own computer. It records your **setup, emotions, thoughts, feelings and outcome** for every trade, and shows a **P&L calendar**, a trade list and insights (which emotions, setups and exit habits make or lose you money).

You can use it two ways, or mix them:

- **Type it in yourself.** Open the page and click **+ New trade**.
- **Tell Claude** (needs Claude Code). Say *"I entered a trade"* and Claude asks the questions and logs your answers. Say *"I'm out"* when you exit.

Nothing is uploaded anywhere. Your trades live in `trades.js` in this folder, or in your browser if you don't connect the file (see below).

---

## 1. Open it

Unzip the folder somewhere you'll keep it (e.g. Documents), then double-click **`index.html`**.
Works in Chrome, Edge, Firefox and Safari. Chrome or Edge recommended (see step 2).

## 2. Choose where manual entries are saved

Click the pill next to the title (**"Saving in this browser"**):

| | How | Good for |
|---|---|---|
| **Connect trades.js** (recommended) | Click **Connect…** and pick the `trades.js` file in this folder. Chrome / Edge only. The browser asks permission again once per visit; just click **Reconnect**. | Everything in one file you can back up or copy. Required if you also log with Claude, so both end up in the same journal. |
| **Browser only** | Do nothing. Entries are kept in this browser. | Quick start, any browser. Use **Export** now and then for a backup; clearing browser data erases them. |

Started in browser mode and connect later? The page offers to move those entries into the file.

## 3. Log trades manually

- **+ New trade** when you get in. Fill what you know: entry, stop, target, setup, why, how you feel.
- **Close trade** (on the open trade card) when you get out: exit price, P&L, why you exited, how you feel, lesson, grade.
- Leave **Net P&L** blank and it's estimated from your prices for common futures (MNQ, NQ, MES, ES, M2K, RTY, MYM, YM, MGC, GC, MCL, CL), marked "est" because fees aren't included. Type the number from your platform for exact P&L.
- Click any calendar day to see that day's trades; **Edit** / **Delete** are on each trade.

## 4. (Optional) Log trades by talking to Claude

Needs [Claude Code](https://claude.com/claude-code) (the desktop app's Code tab, or the CLI) and Python 3.

1. Run the installer once from this folder:
   - Windows: `python install_skill.py`
   - Mac / Linux: `python3 install_skill.py`

   Or open Claude Code and say: *"run install_skill.py in my trade-journal folder"*.
2. Start a **new** Claude Code session and say **"I entered a trade"**. Claude asks a few questions in one message. Answer however you like and it saves your answers.
3. When you're out, say **"I'm out"** (or "stopped out", "took profit"). It asks about the exit, including whether you got out early and why.

Also try: *"log a trade from this morning"*, *"fix my last entry, P&L was 85"*, *"how am I doing this month?"*, *"do I lose more when I trade with FOMO?"*

Keep the page open while you trade; new entries appear within a few seconds. If you move this folder, run the installer again.

---

## Files

| file | what it is |
|---|---|
| `index.html` | the journal page |
| `trades.js` | your trades (the page and Claude both read and write this) |
| `journal.py` | the helper Claude uses to write entries |
| `install_skill.py` | sets up the "I entered a trade" flow in Claude Code |
| `skill/SKILL.md` | the instructions Claude follows (template) |

**Back up** by copying `trades.js` (or **Export** from the page). **Move to a new PC:** copy the whole folder.

---
Made by **The PerpeTraders**. Join us on Discord: https://discord.gg/cGeXfGw3GN

*For education and convenience only. Not financial advice. Trading involves risk.*
