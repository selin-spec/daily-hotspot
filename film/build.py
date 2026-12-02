import json,re
from pathlib import Path
H=Path(__file__).parent
raw=json.load(open(H/'raw.json',encoding='utf8'))
seen=set();out=[]
for i in raw:
    ids=re.findall(r'(?:subject/|/movie/|/tv/)(\d+)',i['作品链接'])
    k=[(i['kind'],x) for x in ids]
    if any(x in seen for x in k): print('dup',i['title']);continue
    seen.update(k)
    rk=[x.strip() for x in i['上榜情况'].split('；') if x.strip()]
    links=[]
    for m in re.finditer(r'(豆瓣|TMDB)：(https?://\S+)',i['作品链接']): links.append([m.group(1),m.group(2)])
    out.append({'no':len(out)+1,'kind':i['kind'],'title':i['title'],'year':i['year'],'orig':i.get('原名',''),'info':i['基本信息'],
      'score':i['评分'],'ranks':rk,'hook':i['开头钩子'],'plot':i['剧情概要'],'links':links})
json.dump(out,open(H/'items.json','w'),ensure_ascii=False)
HTML=r'''<!doctype html><html lang="zh"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Cache-Control" content="no-cache, no-store, must-revalidate"><title>影视爆款库</title><style>
*{box-sizing:border-box}body{margin:0;font-family:-apple-system,"PingFang SC","Microsoft YaHei",sans-serif;background:#fff;color:#1f2937}
.head{padding:20px 28px 6px;display:flex;align-items:baseline;gap:12px}.head h1{margin:0;font-size:20px}.head span{color:#6b7280;font-size:13px}
.bar{position:sticky;top:0;z-index:3;background:#fff;padding:12px 28px;border-bottom:1px solid #eef0f4;display:flex;gap:12px;align-items:center;flex-wrap:wrap}
.bar input{flex:1;min-width:200px;max-width:460px;padding:9px 12px;border:1px solid #d9dee7;border-radius:8px;font:inherit;font-size:14px}.bar input:focus{outline:none;border-color:#2E6DB4}
.bar select{padding:9px 10px;border:1px solid #d9dee7;border-radius:8px;font:inherit;font-size:14px;background:#fff}.bar .n{color:#6b7280;font-size:13px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(290px,1fr));gap:14px;padding:18px 28px 40px;max-width:1400px}
.card{border:1px solid #eef0f4;border-radius:12px;padding:16px 16px 14px;cursor:pointer;display:flex;flex-direction:column;gap:10px;transition:border-color .15s,box-shadow .15s;background:#fff}
.card:hover{border-color:#2E6DB4;box-shadow:0 4px 14px #2e6db41a}.card.on{border-color:#2E6DB4;box-shadow:0 0 0 3px #e3eefb}
.top{display:flex;align-items:center;gap:8px;font-size:12px;color:#9ca3af}.top .v{margin-left:auto;color:#2E6DB4;font-weight:700;font-size:13px}
.tt{font-size:16px;font-weight:700;line-height:1.5;color:#111827}.tt small{font-weight:400;color:#6b7280;font-size:13px;margin-left:4px}
.hk{font-size:13px;line-height:1.65;color:#374151;background:#f7f9fc;border-left:3px solid #2E6DB4;border-radius:4px;padding:8px 10px;flex:1}.hk b{color:#2E6DB4;font-weight:600;margin-right:4px}
.ft{display:flex;flex-wrap:wrap;gap:6px}.tag{padding:2px 9px;border-radius:10px;font-size:12px;background:#f0f6fe;color:#2E6DB4}.tag.m{background:#fff4e5;color:#b45309}
mark{background:#fff3c4;color:inherit;padding:0 1px;border-radius:2px}.empty{padding:60px 28px;color:#9ca3af;text-align:center}
.mask{position:fixed;inset:0;background:#0000002e;z-index:9}
.drawer{position:fixed;top:0;right:0;bottom:0;width:min(520px,92vw);background:#fff;z-index:10;box-shadow:-10px 0 30px #0000001f;display:flex;flex-direction:column;animation:in .18s ease-out}
@keyframes in{from{transform:translateX(30px);opacity:.4}to{transform:none;opacity:1}}@media (prefers-reduced-motion:reduce){.drawer{animation:none}}
.dh{padding:18px 22px;border-bottom:1px solid #eef0f4;display:flex;gap:12px;align-items:flex-start}.dh h2{margin:0;font-size:17px;line-height:1.5;flex:1}
.x{cursor:pointer;color:#6b7280;font-size:22px;line-height:1}.db{padding:18px 22px 30px;overflow:auto;flex:1}
.sec{margin-bottom:18px}.sec h4{margin:0 0 8px;font-size:13px;color:#6b7280;font-weight:600}
.kv{display:flex;flex-direction:column;gap:4px;font-size:13px;color:#4b5563}.story{font-size:14px;line-height:1.9;color:#1f2937;white-space:pre-wrap}a{color:#2E6DB4;margin-right:14px}
</style></head><body>
<div class="head"><h1>影视爆款库</h1><span>来自豆瓣与 TMDB 的榜单作品,跨榜去重后共 __N__ 部</span></div>
<div class="bar"><input id="q" placeholder="搜索片名或开头钩子,支持模糊匹配" oninput="draw()"><select id="t" onchange="draw()"><option value="">电影和电视剧</option><option>电影</option><option>电视剧</option></select><span class="n" id="n"></span></div>
<div class="grid" id="list"></div><div id="dr"></div>
<script>
const D=__DATA__;let cur=null;const $=i=>document.getElementById(i);
const esc=s=>String(s??"").replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
function match(t,q){if(!q)return 1;t=t.toLowerCase();q=q.toLowerCase();if(t.includes(q))return 2;let i=0;for(const c of t)if(c==q[i])i++;return i==q.length?1:0}
function mark(t,q){t=esc(t);if(!q)return t;const k=esc(q);return t.includes(k)?t.split(k).join(`<mark>${k}</mark>`):t}
const sc=x=>(x.score.match(/豆瓣\s*([\d.]+)/)||x.score.match(/TMDB[^\d]*(\d+%)/)||[])[1]||"";
function draw(){const q=$("q").value.trim(),ty=$("t").value;
 const L=D.filter(x=>!ty||x.kind==ty).map(x=>[x,Math.max(match(x.title,q)*2,match(x.hook,q))]).filter(a=>a[1]).sort((a,b)=>b[1]-a[1]).map(a=>a[0]);
 $("n").textContent=(q||ty)?`找到 ${L.length} 部`:`共 ${D.length} 部`;
 $("list").innerHTML=L.map(x=>`<div class="card ${cur==x.no?"on":""}" onclick="open_(${x.no})"><div class="top"><span>${x.kind}</span><span class="v">${sc(x)}</span></div>
  <div class="tt">${mark(x.title,q)}<small>${esc(x.year)}</small></div><div class="hk"><b>开头钩子</b>${mark(x.hook,q)}</div>
  <div class="ft">${x.ranks.slice(0,2).map(r=>`<span class="tag">${esc(r)}</span>`).join("")}${x.ranks.length>2?`<span class="tag m">共上 ${x.ranks.length} 个榜</span>`:""}</div></div>`).join("")||`<div class="empty">没有找到匹配的作品</div>`}
function open_(n){cur=n;const x=D.find(d=>d.no==n);draw();
 $("dr").innerHTML=`<div class="mask" onclick="close_()"></div><div class="drawer"><div class="dh"><h2>${esc(x.title)} ${esc(x.year)}</h2><span class="x" onclick="close_()">×</span></div>
 <div class="db"><div class="sec"><h4>开头钩子</h4><div class="hk"><b></b>${esc(x.hook)}</div></div>
 <div class="sec"><h4>剧情概要</h4><div class="story">${esc(x.plot)}</div></div>
 <div class="sec"><h4>基本信息</h4><div class="kv"><span>${esc(x.kind)}${x.orig?" · 原名:"+esc(x.orig):""}</span><span>${esc(x.info)}</span><span>${esc(x.score)}</span></div></div>
 <div class="sec"><h4>上榜情况</h4><div class="kv">${x.ranks.map(r=>`<span>${esc(r)}</span>`).join("")}</div></div>
 <div class="sec"><h4>作品链接</h4>${x.links.map(l=>`<a href="${esc(l[1])}" target="_blank" rel="noopener">${l[0]}</a>`).join("")}</div></div></div>`}
function close_(){cur=null;$("dr").innerHTML="";draw()}
document.addEventListener("keydown",e=>{if(e.key=="Escape")close_()});draw();
</script></body></html>'''
o=H.parent/'film_library.html'
o.write_text(HTML.replace('__DATA__',json.dumps(out,ensure_ascii=False).replace('</','<\\/')).replace('__N__',str(len(out))),encoding='utf8')
print(len(out),o.stat().st_size)
