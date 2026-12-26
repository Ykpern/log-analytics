"""Analyze a multi-service log stream, rank noisy services, compute error-rate thresholds and compare service-level error totals."""
from collections import defaultdict
from log_aggregator import aggregate

def base_run(data):
    events = data['events']
    groups = defaultdict(list)
    for event in events:
        groups[event['service']].append(event)
    overview = aggregate(events)
    services = {k: aggregate(v) for k, v in groups.items()}
    alerts = [{'service': k, 'error_rate': v['error_rate_percent']} for k, v in services.items() if v['error_rate_percent'] >= data.get('threshold', 25)]
    return {'aggregate': overview, 'services': services, 'alerts': sorted(alerts, key=lambda r: -r['error_rate']), 'busiest': max(services, key=lambda k: services[k]['total']) if services else None}


from error_fingerprints import analyze as engineering_analysis

def run(data):
    """Execute core and independent engineering analyses on a shared scenario."""
    report = base_run(data)
    return {**report, "engineering_analysis": engineering_analysis(data)}
