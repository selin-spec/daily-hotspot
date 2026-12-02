import docx,re,json,collections
d=docx.Document('/Users/mac/.kiro/crew/workspace/广大大-Top创意前100-剧情文档.docx')
items=[];cur=None
for p in d.paragraphs:
    t=p.text.strip()
    m=re.match(r'第(\d+)名\s*展示估值\s*(.+)',t)
    if p.style.name=='Heading 2' and m:
        cur={'rank':int(m.group(1)),'val':m.group(2).strip()};items.append(cur);continue
    if cur is None: continue
    if p.style.name.startswith('Heading'): cur=None;continue
    m=re.match(r'(素材类型|投放产品|时长|开头钩子|剧情概要|视频链接|[^：]{1,8})：(.*)',t,re.S)
    if m: cur[m.group(1)]=m.group(2).strip()
    else: cur.setdefault('_x',[]).append(t)
print(len(items)); print(collections.Counter(k for i in items for k in i))
# clusters
par={i['rank']:i['rank'] for i in items}
def f(x):
    while par[x]!=x: par[x]=par[par[x]];x=par[x]
    return x
for i in items:
    s=(i.get('剧情概要','')[:40]+' '+i.get('开头钩子','')[:20])
    m=re.search(r'与第([\d、]+)名',s)
    if m:
        for n in re.findall(r'\d+',m.group(1)):
            if int(n) in par: par[f(i['rank'])]=f(int(n))
links=collections.defaultdict(list)
for i in items: links[i.get('视频链接')].append(i['rank'])
for l,r in links.items():
    if len(r)>1: print('dup link',r)
json.dump(items,open('raw.json','w'),ensure_ascii=False,indent=1)
cl=collections.defaultdict(list)
for i in items: cl[f(i['rank'])].append(i['rank'])
print({k:v for k,v in cl.items() if len(v)>1}); print(len(cl))
