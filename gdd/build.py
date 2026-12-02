import json,re
from pathlib import Path
H=Path(__file__).parent
raw=json.load(open(H/'raw.json',encoding='utf8'))
par={i['rank']:i['rank'] for i in raw}
def f(x):
    while par[x]!=x: par[x]=par[par[x]];x=par[x]
    return x
for i in raw:
    m=re.search(r'与第([\d、]+)名',i['剧情概要'][:40]+' '+i['开头钩子'][:20])
    if m:
        for n in re.findall(r'\d+',m.group(1)):
            if int(n) in par: par[f(i['rank'])]=f(int(n))
def num(v):
    m=re.match(r'([\d.]+)(亿|万)?',v); x=float(m.group(1)); return x*(1e8 if m.group(2)=='亿' else 1e4 if m.group(2)=='万' else 1)
cl={}
for i in raw: cl.setdefault(f(i['rank']),[]).append(i)
out=[]
for k,g in sorted(cl.items()):
    g.sort(key=lambda x:x['rank']); m=g[0]
    days=re.search(r'投放\s*(\d+)\s*天',m['投放产品'])
    out.append({'rank':m['rank'],'val':m['val'],'type':m['素材类型'],'dur':m['时长'],'days':days.group(1) if days else '',
      'hook':m['开头钩子'],'plot':m['剧情概要'],'link':m['视频链接'],
      'merged':[x['rank'] for x in g[1:]],'total':round(sum(num(x['val']) for x in g)/1e8,2)})
json.dump(out,open(H/'items.json','w'),ensure_ascii=False,indent=1)
HTML=r'''<!doctype html><html lang="zh"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Cache-Control" content="no-cache, no-store, must-revalidate"><title>广大大爆款库</title><style>
*{box-sizing:border-box}body{margin:0;font-family:-apple-system,"PingFang SC","Microsoft YaHei",sans-serif;background:#fff;color:#1f2937}
.head{padding:20px 28px 6px;display:flex;align-items:baseline;gap:12px}.head h1{margin:0;font-size:20px}.head span{color:#6b7280;font-size:13px}
.bar{position:sticky;top:0;z-index:3;background:#fff;padding:12px 28px;border-bottom:1px solid #eef0f4;display:flex;gap:12px;align-items:center;flex-wrap:wrap}
.bar input{flex:1;min-width:200px;max-width:460px;padding:9px 12px;border:1px solid #d9dee7;border-radius:8px;font:inherit;font-size:14px}.bar input:focus{outline:none;border-color:#2E6DB4}
.bar select{padding:9px 10px;border:1px solid #d9dee7;border-radius:8px;font:inherit;font-size:14px;background:#fff}
.bar .n{color:#6b7280;font-size:13px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(290px,1fr));gap:14px;padding:18px 28px 40px;max-width:1400px}
.card{border:1px solid #eef0f4;border-radius:12px;padding:16px 16px 14px;cursor:pointer;display:flex;flex-direction:column;gap:10px;transition:border-color .15s,box-shadow .15s;background:#fff}
.card:hover{border-color:#2E6DB4;box-shadow:0 4px 14px #2e6db41a}.card.on{border-color:#2E6DB4;box-shadow:0 0 0 3px #e3eefb}
.top{display:flex;align-items:center;gap:8px;font-size:12px;color:#9ca3af}.top .v{margin-left:auto;color:#2E6DB4;font-weight:700;font-size:13px}
.tt{font-size:15px;font-weight:700;line-height:1.55;color:#111827}
.hk{font-size:13px;line-height:1.65;color:#374151;background:#f7f9fc;border-left:3px solid #2E6DB4;border-radius:4px;padding:8px 10px;flex:1}
.hk b{color:#2E6DB4;font-weight:600;margin-right:4px}
.ft{display:flex;flex-wrap:wrap;gap:6px}.tag{padding:2px 9px;border-radius:10px;font-size:12px;background:#f0f6fe;color:#2E6DB4}.tag.m{background:#fff4e5;color:#b45309}
mark{background:#fff3c4;color:inherit;padding:0 1px;border-radius:2px}
.empty{padding:60px 28px;color:#9ca3af;text-align:center}
.mask{position:fixed;inset:0;background:#0000002e;z-index:9}
.drawer{position:fixed;top:0;right:0;bottom:0;width:min(520px,92vw);background:#fff;z-index:10;box-shadow:-10px 0 30px #0000001f;display:flex;flex-direction:column;animation:in .18s ease-out}
@keyframes in{from{transform:translateX(30px);opacity:.4}to{transform:none;opacity:1}}@media (prefers-reduced-motion:reduce){.drawer{animation:none}}
.dh{padding:18px 22px;border-bottom:1px solid #eef0f4;display:flex;gap:12px;align-items:flex-start}.dh h2{margin:0;font-size:17px;line-height:1.5;flex:1}
.x{cursor:pointer;color:#6b7280;font-size:22px;line-height:1}.db{padding:18px 22px 30px;overflow:auto;flex:1}
.sec{margin-bottom:18px}.sec h4{margin:0 0 8px;font-size:13px;color:#6b7280;font-weight:600}
.kv{display:flex;flex-wrap:wrap;gap:6px 18px;font-size:13px;color:#4b5563}
.story{font-size:14px;line-height:1.9;color:#1f2937;white-space:pre-wrap}a{color:#2E6DB4}
</style></head><body>
<div class="head"><h1>广大大爆款库</h1><span>短剧「Top创意」按展示估值排序的前 100 条,重复剪辑版合并后共 __N__ 条</span></div>
<div class="bar"><input id="q" placeholder="搜索开头钩子或剧情,支持模糊匹配" oninput="draw()"><select id="t" onchange="draw()"></select><span class="n" id="n"></span></div>
<div class="grid" id="list"></div><div id="dr"></div>
<script>
const D=__DATA__;let cur=null;const $=i=>document.getElementById(i);
const esc=s=>String(s??"").replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
const kind=t=>t.replace(/(（.*|\(.*)$/,"");
const TY=[...new Set(D.map(x=>kind(x.type)))];$("t").innerHTML='<option value="">全部素材类型</option>'+TY.map(t=>`<option>${esc(t)}</option>`).join("");
function match(t,q){if(!q)return 1;t=t.toLowerCase();q=q.toLowerCase();if(t.includes(q))return 2;let i=0;for(const c of t)if(c==q[i])i++;return i==q.length?1:0}
function mark(t,q){t=esc(t);if(!q)return t;const k=esc(q);return t.includes(k)?t.split(k).join(`<mark>${k}</mark>`):t}
function draw(){const q=$("q").value.trim(),ty=$("t").value;
 const L=D.filter(x=>!ty||kind(x.type)==ty).map(x=>[x,Math.max(match(x.hook,q),match(x.plot,q))]).filter(a=>a[1]).sort((a,b)=>b[1]-a[1]).map(a=>a[0]);
 $("n").textContent=(q||ty)?`找到 ${L.length} 条`:`共 ${D.length} 条`;
 $("list").innerHTML=L.map(x=>`<div class="card ${cur==x.rank?"on":""}" onclick="open_(${x.rank})"><div class="top"><span>#${x.rank}</span><span class="v">展示估值 ${esc(x.val)}</span></div>
  <div class="hk"><b>开头钩子</b>${mark(x.hook,q)}</div>
  <div class="ft"><span class="tag">${esc(kind(x.type))}</span>${x.merged.length?`<span class="tag m">已合并 ${x.merged.length} 个剪辑版</span>`:""}</div></div>`).join("")||`<div class="empty">没有找到匹配的创意</div>`}
function open_(r){cur=r;const x=D.find(d=>d.rank==r);draw();
 $("dr").innerHTML=`<div class="mask" onclick="close_()"></div><div class="drawer"><div class="dh"><h2>第 ${x.rank} 名 · 展示估值 ${esc(x.val)}</h2><span class="x" onclick="close_()">×</span></div>
 <div class="db"><div class="sec"><h4>开头钩子</h4><div class="hk"><b></b>${esc(x.hook)}</div></div>
 <div class="sec"><h4>剧情概要</h4><div class="story">${esc(x.plot)}</div></div>
 <div class="sec"><h4>规格</h4><div class="kv"><span>素材类型:${esc(x.type)}</span><span>时长:${esc(x.dur)}</span>${x.days?`<span>已投放:${x.days} 天</span>`:""}</div></div>
 ${x.merged.length?`<div class="sec"><h4>已合并的重复剪辑版</h4><div class="kv"><span>原榜单第 ${x.merged.join("、")} 名,内容相同,不再重复收录;合计展示估值约 ${x.total} 亿</span></div></div>`:""}
 <div class="sec"><h4>原视频</h4><a href="${esc(x.link)}" target="_blank" rel="noopener">打开原视频链接</a></div></div></div>`}
function close_(){cur=null;$("dr").innerHTML="";draw()}
document.addEventListener("keydown",e=>{if(e.key=="Escape")close_()});draw();
</script></body></html>'''
o=H.parent/'gdd_library.html'
o.write_text(HTML.replace('__DATA__',json.dumps(out,ensure_ascii=False).replace('</','<\\/')).replace('__N__',str(len(out))),encoding='utf8')
print(len(out),o.stat().st_size)
