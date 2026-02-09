#!/usr/bin/env python3
"""
Fast Granola transcript writer.
Reads transcript from stdin, writes to appropriate location.

Usage: echo "$TRANSCRIPT" | python3 sync_granola_transcript.py "Meeting Title" "2026-01-16" "meeting-id"
"""

import sys
import os
import re

def sanitize_filename(title):
    """Remove/replace characters that aren't filesystem-safe."""
    # Replace problematic characters
    title = re.sub(r'[<>:"/\\|?*]', '', title)
    title = re.sub(r'\s+', ' ', title).strip()
    return title

def get_destination(title):
    """Route based on title keywords."""
    title_lower = title.lower()

    if any(kw in title_lower for kw in ['daisy', 'tracy', 'descript']):
        return 'Descript/Knowledge/Granola'
    elif any(kw in title_lower for kw in ['ai detector', 'jen ', 'jenna', 'revant', 'mark pauley', 'kelly']):
        return 'Superhuman/Problems/Low AI Detector Market Share/Knowledge/Granola'
    elif any(kw in title_lower for kw in ['ai creative', 'video generation']):
        return 'Superhuman/Problems/Ad Creative Bottleneck/AI Creative Loop/Knowledge/Granola'
    elif any(kw in title_lower for kw in ['ad bidding', 'ltv 2', 'ltv2', 'george', 'chiru']):
        return 'Superhuman/Problems/Bad Signal Quality for Ad Bidding/Knowledge/Granola'
    elif any(kw in title_lower for kw in ['mobile', 'nitin', 'paid acq epd', 'roxane']):
        return 'Superhuman/Problems/Low Mobile Web LTV/Knowledge/Granola'
    elif any(kw in title_lower for kw in ['reforge', 'marissa']):
        return 'Personal/Knowledge/Granola'
    else:
        return 'Superhuman/Knowledge/Granola'

def main():
    if len(sys.argv) < 4:
        print("Usage: echo $TRANSCRIPT | python3 sync_granola_transcript.py 'Title' 'YYYY-MM-DD' 'meeting-id'", file=sys.stderr)
        sys.exit(1)

    title = sys.argv[1]
    date = sys.argv[2]
    meeting_id = sys.argv[3]

    # Read transcript from stdin
    transcript = sys.stdin.read()

    # Determine destination
    base_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    dest_folder = get_destination(title)
    full_dest = os.path.join(base_path, dest_folder)

    # Create directory if needed
    os.makedirs(full_dest, exist_ok=True)

    # Create filename
    safe_title = sanitize_filename(title)
    filename = f"{date} - {safe_title}.md"
    filepath = os.path.join(full_dest, filename)

    # Format content
    content = f"""# {title}

**Date:** {date}
**Meeting ID:** {meeting_id}

---

{transcript}
"""

    # Write file
    with open(filepath, 'w') as f:
        f.write(content)

    print(f"Written: {filepath}")

    # Append to tracking file
    tracking_file = os.path.join(base_path, 'Knowledge/synced_granola_ids.txt')
    with open(tracking_file, 'a') as f:
        f.write(f"{meeting_id} # {date} {title}\n")

    print(f"Tracked: {meeting_id}")

if __name__ == '__main__':
    main()
