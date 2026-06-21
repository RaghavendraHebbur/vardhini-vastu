import json, gzip, hashlib
with open('loc-data-batch5.json','r',encoding='utf-8') as f:
    pages = json.load(f)
raw = json.dumps(pages, ensure_ascii=False).encode('utf-8')
gz = gzip.compress(raw, compresslevel=9)
hx = gz.hex()
md5 = hashlib.md5(gz).hexdigest()
print(f"Raw JSON: {len(raw)} bytes")
print(f"Gzipped:  {len(gz)} bytes")
print(f"Hex:      {len(hx)} chars")
print(f"MD5:      {md5}")
# Write chunks
CHUNK = 1600
chunks = [hx[i:i+CHUNK] for i in range(0, len(hx), CHUNK)]
print(f"Chunks:   {len(chunks)} x {CHUNK}")
with open('batch5_chunks.txt','w',encoding='utf-8') as f:
    for i, c in enumerate(chunks, 1):
        f.write(f"CHUNK{i} ({len(c)} chars):\n{c}\n\n")
print("Wrote batch5_chunks.txt")
