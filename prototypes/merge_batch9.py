import json
with open('loc-data.json','r',encoding='utf-8') as f:
    master=json.load(f)
with open('loc-data-batch9.json','r',encoding='utf-8') as f:
    b9=json.load(f)
prefixed_slugs={d['slug'] for d in b9}
bare_slugs={s.replace('vastu-consultant-','') for s in prefixed_slugs}
master=[d for d in master if d['slug'] not in prefixed_slugs and d['slug'] not in bare_slugs]
master.extend(b9)
with open('loc-data.json','w',encoding='utf-8') as f:
    json.dump(master,f,ensure_ascii=False,indent=2)
print(f'Master now has {len(master)} entries')
for d in master[-5:]:
    print(' ',d['slug'])
