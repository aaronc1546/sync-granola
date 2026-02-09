---
name: sync-granola
description: Sync meeting transcripts from Granola to local storage. Use when syncing granola, sync meetings, download transcripts, or after a day of meetings.
---

# Sync Granola

Syncs unsynced Granola meeting transcripts to local storage with auto-routing.

Uses the `granola-native` MCP (`mcp__granola-native__*` tools) for discovery and transcript fetch.

---

## Tracking File

`Knowledge/synced_granola_ids.txt` — one meeting ID per line. Check this to avoid re-syncing.

---

## Execution Flow

### Step 1: List Meetings

```
mcp__granola-native__list_meetings(time_range="last_30_days")
```

### Step 2: Read Tracking File

Read `Knowledge/synced_granola_ids.txt` (create if missing).

### Step 3: Filter

Remove from the list:
- IDs already in tracking file
- Meetings matching skip list (see below)

### Step 4: Present Unsynced Meetings

Show user the unsynced meetings for confirmation:

```
Found X unsynced meetings (Y already synced):

1. Aaron / Mike G 1:1 (Jan 23)
2. Paid Acq EPD Check-in (Jan 23)
3. Video Generation Weekly (Jan 22)

Proceed with sync? (y/skip numbers/n)
```

### Step 5: Launch Background Sub-Agent

Use the Task tool with `run_in_background: true`:

```
Task tool parameters:
- subagent_type: "general-purpose"
- run_in_background: true
- description: "Sync Granola transcripts"
- prompt: [constructed from template below]
```

### Step 6: Return Immediately

Report to user:
```
Syncing X meetings in background. Daily planning can continue.
Check Knowledge/granola-sync-summary.md when done.
```

---

## Sub-Agent Prompt Template

Construct this prompt for the background sub-agent:

```markdown
# Granola Sync Task

Sync the following meetings from Granola to local storage.

## Meetings to Sync

[List of meeting IDs, titles, and dates from Step 4]

## Process

1. **Read tracking file:** `Knowledge/synced_granola_ids.txt` (skip IDs already present)

2. **Fetch transcripts (PARALLEL):**
   - Use `mcp__granola-native__get_meeting_transcript(meeting_id=id)` for each meeting
   - Skip any that return "no transcript available"

3. **Write files via Python script (PARALLEL):**
   ```bash
   cat << 'EOF' | python3 Tools/sync_granola_transcript.py "Meeting Title" "YYYY-MM-DD" "meeting-id"
   [transcript content]
   EOF
   ```

4. **Write summary file:** `Knowledge/granola-sync-summary.md`

## Routing Rules

The Python script auto-routes by title keywords (first match wins):

| Pattern | Destination |
|---------|-------------|
| daisy, tracy, descript | `Descript/Knowledge/Granola/` |
| ai detector, jen, jenna, revant, mark pauley, kelly | `Superhuman/Problems/Low AI Detector Market Share/Knowledge/Granola/` |
| ai creative, video generation | `Superhuman/Problems/Ad Creative Bottleneck/AI Creative Loop/Knowledge/Granola/` |
| ad bidding, ltv 2, ltv2, george, chiru | `Superhuman/Problems/Bad Signal Quality for Ad Bidding/Knowledge/Granola/` |
| mobile, nitin, paid acq epd, roxane | `Superhuman/Problems/Low Mobile Web LTV/Knowledge/Granola/` |
| reforge, marissa | `Personal/Knowledge/Granola/` |
| (default) | `Superhuman/Knowledge/Granola/` |

## Skip List

Skip meetings matching:
- "Instant meeting" (ad-hoc, usually not valuable)
- Meetings < 2 minutes duration (if detectable)
- No transcript available

## Summary File Format

Write to `Knowledge/granola-sync-summary.md`:

```markdown
# Granola Sync Summary - YYYY-MM-DD

## Synced (X meetings)

| Meeting | Date | Destination | Confidence |
|---------|------|-------------|------------|
| Aaron / Mike G 1:1 | 2026-01-23 | Superhuman/Knowledge/Granola/ | high |
| Paid Acq EPD Check-in | 2026-01-23 | Low Mobile Web LTV/.../Granola/ | high |
| Random Standup | 2026-01-23 | Superhuman/Knowledge/Granola/ | low (default) |

## Skipped (X meetings)
- "Instant meeting" (skip list)
- "Quick chat" (no transcript)

## Review Needed
- None (or list meetings routed with low confidence)
```

Confidence levels:
- **high** — matched a routing keyword
- **low (default)** — no keyword match, went to default location

## Output

When complete, confirm: "Granola sync complete. Summary written to Knowledge/granola-sync-summary.md"
```

---

## Skip List

Skip meetings matching:
- "Instant meeting" (ad-hoc, usually not valuable)
- Meetings < 2 minutes duration (if detectable)
- No transcript available

---

## Manual Override

If user specifies meetings by name, sync only those. Otherwise sync all unsynced from last 30 days.

---

## Performance

- Returns immediately to caller (background sub-agent)
- Sub-agent runs in background (~30-60 seconds)
- Summary available when complete

---

## Why Bash/Python Instead of Write Tool

The Write tool streams content character-by-character through the LLM, which takes minutes for large transcripts (5,000-15,000 words each). The Python script writes directly to disk via stdin pipe, bypassing this bottleneck entirely.

---

## Known Issues

- `get_meeting_transcript` requires a paid Granola workspace. If it returns a paid tier error, ask the user to verify their Granola plan before falling back to summaries.
