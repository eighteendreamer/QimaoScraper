import json
from json import JSONDecoder
p='qimao_books.json'
with open(p,'r',encoding='utf-8') as f:
    s=f.read()

# 方式1: 尝试 json.load
try:
    data=json.loads(s)
    print('json.loads ->', type(data), len(data) if hasattr(data,'__len__') else 'no len')
except Exception as e:
    print('json.loads failed:', e)

# 方式2: raw_decode 循环
decoder = JSONDecoder()
idx=0
items=[]
try:
    while idx < len(s):
        while idx < len(s) and s[idx].isspace():
            idx+=1
        if idx>=len(s):
            break
        obj, next_idx = decoder.raw_decode(s, idx)
        idx = next_idx
        if isinstance(obj, list):
            items.extend(obj)
        else:
            items.append(obj)
except Exception as e:
    print('raw_decode loop stopped:', e)

print('raw_decode items count=', len(items))

# 方式3: 尝试按行解析 JSONL
lines_count=0
items2=[]
with open(p,'r',encoding='utf-8') as f:
    for line in f:
        line=line.strip()
        if not line:
            continue
        try:
            items2.append(json.loads(line))
        except:
            pass
print('per-line parsed count=', len(items2))
