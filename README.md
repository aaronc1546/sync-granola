# Sync Granola

Claude Code skill for syncing Granola meeting transcripts to local storage with auto-routing.

## What It Does

Pulls unsynced meeting transcripts from Granola and saves them locally, auto-routed to the right folder based on meeting title keywords (attendees, project names, etc.).

- Discovers unsynced meetings from the last 30 days
- Fetches full transcripts via Granola MCP
- Routes each transcript to the correct project folder
- Tracks synced IDs to avoid duplicates
- Runs in the background so you can keep working

## Prerequisites

### 1. Claude Code

You need [Claude Code](https://docs.anthropic.com/en/docs/claude-code) installed.

### 2. Granola MCP Server

This skill requires the `granola-native` MCP server configured in Claude Code. It uses:
- `mcp__granola-native__list_meetings` to discover meetings
- `mcp__granola-native__get_meeting_transcript` to fetch transcripts

**Note:** `get_meeting_transcript` requires a paid Granola workspace. Free tier only returns AI summaries.

### 3. Python 3

The transcript writer script uses Python 3 (no external dependencies).

### 4. File Structure

The skill needs a tracking file and destination folders:

```
your-project/
├── Knowledge/
│   └── synced_granola_ids.txt   # Tracking file (created automatically)
└── Tools/
    └── sync_granola_transcript.py  # Copy from this repo
```

## Install

1. Add the skill:
   ```bash
   claude skill add --from https://github.com/aaronc1546/sync-granola
   ```

2. Copy `Tools/sync_granola_transcript.py` to your project's `Tools/` directory.

## Usage

```
/sync-granola
```

The skill will list unsynced meetings, let you confirm, then sync in the background.

## What to Customize

### Routing Rules

The Python script (`Tools/sync_granola_transcript.py`) routes transcripts based on title keywords. **You need to update the routing rules for your own projects.**

Open `sync_granola_transcript.py` and edit the `get_destination()` function:

```python
def get_destination(title):
    title_lower = title.lower()

    # Add your own routing rules here
    if any(kw in title_lower for kw in ['your-project', 'teammate-name']):
        return 'Path/To/Your/Project/Knowledge/Granola'
    else:
        return 'Knowledge/Granola'  # Default fallback
```

The current rules are configured for Aaron's project structure. Replace them with paths and keywords that match your setup.

### Skip List

In SKILL.md, the skip list filters out meetings not worth syncing:
- "Instant meeting" (ad-hoc calls)
- Meetings < 2 minutes
- No transcript available

Add patterns for meetings you don't need transcripts for.

## How It Works

1. Lists meetings from last 30 days via Granola MCP
2. Filters out already-synced IDs (from `Knowledge/synced_granola_ids.txt`)
3. Shows you the unsynced list for confirmation
4. Launches a background sub-agent that:
   - Fetches each transcript in parallel
   - Pipes transcript content through the Python script
   - Script routes to the right folder and appends to tracking file
5. Writes a summary to `Knowledge/granola-sync-summary.md`

## Known Issues

- `get_meeting_transcript` requires a paid Granola workspace. If it fails with a paid tier error, check your Granola plan.
- The Python script auto-appends to the tracking file. Don't manually add IDs to `synced_granola_ids.txt` or you'll get duplicates.
