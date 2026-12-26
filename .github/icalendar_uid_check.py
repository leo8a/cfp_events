#!/usr/bin/env python
"""Fail if any VEVENT in the generated calendar has a missing or duplicated UID."""

import sys
from collections import Counter

from icalendar import Calendar

events = Calendar.from_ical(open('assets/cfp_calendar.ics', 'rb').read()).walk('VEVENT')
missing = [str(e.get('summary')) for e in events if 'uid' not in e]
dupes = [uid for uid, n in Counter(str(e['uid']) for e in events if 'uid' in e).items() if n > 1]

for name in missing:
    print(f'Missing UID: {name}')
for uid in dupes:
    print(f'Duplicate UID: {uid}')

sys.exit(1 if missing or dupes else 0)
