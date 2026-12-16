# Download an Impect sandbox export (one-cell CSV holding a JSON document) and store it as raw/<name>.json
import sys, csv, json, urllib.request, io
csv.field_size_limit(10**9)
url, name = sys.argv[1], sys.argv[2]
txt = urllib.request.urlopen(url).read().decode('utf8')
rows = list(csv.reader(io.StringIO(txt)))
assert rows[0] == ['json'] and len(rows) == 2, rows[0]
d = json.loads(rows[1][0])
json.dump(d, open(f'raw/{name}.json', 'w'), ensure_ascii=False)
print(name, 'keys', list(d)[:20], 'bytes', len(rows[1][0]))
