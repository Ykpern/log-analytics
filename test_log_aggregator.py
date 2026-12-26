from log_aggregator import aggregate
data = [{'level': 'INFO', 'service': 'api', 'message': 'ok'}, {'level': 'ERROR', 'service': 'db', 'message': 'timeout'}]
r = aggregate(data)
assert r['error_rate_percent'] == 50
assert r['top_errors'] == [('timeout', 1)]
assert aggregate([])['total'] == 0
print('3 checks passed')
