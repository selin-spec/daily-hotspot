import docx,re,json,collections
d=docx.Document('/Users/mac/.kiro/crew/workspace/国内外影视榜单-电影与电视剧作品文档.docx')
items=[];cur=None;kind=''
for p in d.paragraphs:
    t=p.text.strip();s=p.style.name
    if s=='Heading 1':
        kind='电影' if '电影' in t[:8] else '电视剧' if '电视剧' in t[:9] or '剧' in t[:9] else ''
        cur=None;continue
    if s=='Heading 2':
        m=re.match(r'(\d+)\.\s*(.+?)(?:（(\d{4})(?:[^）]*)?）)?$',t)
        cur={'kind':kind,'title':m.group(2).strip() if m else t,'year':(m.group(3) or '') if m else ''};items.append(cur);continue
    if cur is None: continue
    m=re.match(r'(原名|基本信息|评分|上榜情况|开头钩子|剧情概要|作品链接)：(.*)',t,re.S)
    if m: cur[m.group(1)]=m.group(2).strip()
print(len(items),collections.Counter(i['kind'] for i in items),collections.Counter(k for i in items for k in i))
key=collections.Counter((i['title'],i['year']) for i in items);print([k for k,v in key.items() if v>1])
nm=collections.Counter(i.get('原名','') for i in items if i.get('原名'));print([k for k,v in nm.items() if v>1])
pl=collections.Counter(i.get('剧情概要','')[:40] for i in items);print([k for k,v in pl.items() if v>1])
json.dump(items,open('raw.json','w'),ensure_ascii=False,indent=1)
print(items[200])
