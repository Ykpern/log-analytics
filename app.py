import argparse
import json
from collections import Counter
from pathlib import Path

def aggregate(events):
    events = list(events)
    severity = Counter((e['level'].upper() for e in events))
    services = Counter((e['service'] for e in events))
    errors = Counter((e['message'] for e in events if e['level'].upper() in {'ERROR', 'CRITICAL'}))
    return {'total': len(events), 'severity': dict(severity), 'services': dict(services), 'error_rate_percent': round(100 * sum(errors.values()) / len(events), 2) if events else 0, 'top_errors': errors.most_common(5)}
if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('log', type=Path)
    a = p.parse_args()
    print(json.dumps(aggregate((json.loads(s) for s in a.log.read_text().splitlines() if s.strip())), indent=2))
