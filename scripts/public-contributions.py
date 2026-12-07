"""Convert GitHub's public calendar into gh-space-shooter input."""

import json
import re
import sys
from datetime import datetime, timedelta, timezone
from urllib.parse import quote
from urllib.request import urlopen

username = sys.argv[1]
today = datetime.now(timezone.utc).date()
start = today.replace(month=1, day=1)
url = f'https://github.com/users/{quote(username, safe="")}/contributions?from={start}&to={today}'
with urlopen(url, timeout=30) as response:
    html = response.read().decode()

cells = {day: (cell, int(level)) for day, cell, level in re.findall(
    r'data-date="([\d-]+)" id="([^"]+)" data-level="([0-4])"', html
)}
counts = dict(re.findall(r'<tool-tip[^>]* for="([^"]+)"[^>]*>\s*(No|[\d,]+) contributions? on ', html))
weeks = []
total = 0
for offset in range((today - start).days + 1):
    day = start + timedelta(days=offset)
    stamp = day.isoformat()
    cell, level = cells[stamp]
    count = counts[cell]
    count = 0 if count == 'No' else int(count.replace(',', ''))
    if not weeks or day.weekday() == 6:
        weeks.append({'days': []})
    weeks[-1]['days'].append({'date': stamp, 'count': count, 'level': level})
    total += count

json.dump({'username': username, 'total_contributions': total, 'weeks': weeks}, sys.stdout)
