#!/usr/bin/env python3
"""生成"爆款剧情库"页面 hotspot/viral_library.html。
数据:stories.json(从《魔剪爆款库-故事提示词汇总》解析的650条前贴剧情)+ hooks.json(提炼的核心钩子)。"""
import json, re
from pathlib import Path

HERE = Path(__file__).parent
stories = json.load(open(HERE / "stories.json", encoding="utf8"))
hooks = json.load(open(HERE / "hooks.json", encoding="utf8"))
items = []
for x in stories:
    story = x["story"]
    cons = ""
    m = re.search(r"\n?生成约束[::](.*)$", story, re.S)
    if m:
        cons, story = m.group(1).strip(), story[:m.start()].strip()
    items.append({"no": x["no"], "title": x["title"], "hook": hooks.get(str(x["no"]), ""), "tags": x["tags"],
                  "duration": x["duration"], "ratio": x["ratio"], "created": x["created"], "story": story, "cons": cons})

HTML = r'''<!doctype html><html lang="zh"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Cache-Control" content="no-cache, no-store, must-revalidate"><title>爆款剧情库</title><style>
*{box-sizing:border-box}body{margin:0;font-family:-apple-system,"PingFang SC","Microsoft YaHei",sans-serif;background:#fff;color:#1f2937}
.head{padding:20px 28px 6px;display:flex;align-items:baseline;gap:12px}.head h1{margin:0;font-size:20px}.head span{color:#6b7280;font-size:13px}
.bar{position:sticky;top:0;z-index:3;background:#fff;padding:12px 28px;border-bottom:1px solid #eef0f4;display:flex;gap:12px;align-items:center}
.bar input{flex:1;max-width:460px;padding:9px 12px;border:1px solid #d9dee7;border-radius:8px;font:inherit;font-size:14px}.bar input:focus{outline:none;border-color:#2E6DB4}
.bar .n{color:#6b7280;font-size:13px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(270px,1fr));gap:14px;padding:18px 28px 40px;max-width:1400px}
.card{border:1px solid #eef0f4;border-radius:12px;padding:16px 16px 14px;cursor:pointer;display:flex;flex-direction:column;gap:10px;transition:border-color .15s,box-shadow .15s;background:#fff}
.card:hover{border-color:#2E6DB4;box-shadow:0 4px 14px #2e6db41a}.card.on{border-color:#2E6DB4;box-shadow:0 0 0 3px #e3eefb}
.no{font-size:12px;color:#9ca3af}.tt{font-size:15.5px;font-weight:700;line-height:1.5;color:#111827}
.hk{font-size:13px;line-height:1.65;color:#374151;background:#f7f9fc;border-left:3px solid #2E6DB4;border-radius:4px;padding:8px 10px;flex:1}
.hk b{color:#2E6DB4;font-weight:600;margin-right:4px}
mark{background:#fff3c4;color:inherit;padding:0 1px;border-radius:2px}
.empty{padding:60px 28px;color:#9ca3af;text-align:center}
.mask{position:fixed;inset:0;background:#0000002e;z-index:9}
.drawer{position:fixed;top:0;right:0;bottom:0;width:min(520px,92vw);background:#fff;z-index:10;box-shadow:-10px 0 30px #0000001f;display:flex;flex-direction:column;animation:in .18s ease-out}
@keyframes in{from{transform:translateX(30px);opacity:.4}to{transform:none;opacity:1}}@media (prefers-reduced-motion:reduce){.drawer{animation:none}}
.dh{padding:18px 22px;border-bottom:1px solid #eef0f4;display:flex;gap:12px;align-items:flex-start}.dh h2{margin:0;font-size:17px;line-height:1.5;flex:1}
.x{cursor:pointer;color:#6b7280;font-size:22px;line-height:1}.db{padding:18px 22px 30px;overflow:auto;flex:1}
.sec{margin-bottom:18px}.sec h4{margin:0 0 8px;font-size:13px;color:#6b7280;font-weight:600}
.tags{display:flex;flex-wrap:wrap;gap:6px}.tag{padding:2px 9px;border-radius:10px;font-size:12px;background:#f0f6fe;color:#2E6DB4}
.kv{display:flex;flex-wrap:wrap;gap:6px 18px;font-size:13px;color:#4b5563}
.story{font-size:14px;line-height:1.9;color:#1f2937;white-space:pre-wrap}.story .say{color:#7c3aed;font-weight:600}
.cons{font-size:12.5px;color:#6b7280;line-height:1.7}
</style></head><body>
<div class="head"><h1>爆款剧情库</h1><span>来自魔剪 AI 前贴爆款库,共 __N__ 条已跑量前贴剧情</span></div>
<div class="bar"><input id="q" placeholder="搜索爆款标题,支持模糊匹配" oninput="draw()"><span class="n" id="n"></span></div>
<div class="grid" id="list"></div><div id="dr"></div>
<script>
const D=__DATA__;let cur=null;const $=i=>document.getElementById(i);
const esc=s=>String(s??"").replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
function match(t,q){if(!q)return 1;t=t.toLowerCase();q=q.toLowerCase();if(t.includes(q))return 2;let i=0;for(const c of t)if(c==q[i])i++;return i==q.length?1:0}
function mark(t,q){t=esc(t);if(!q)return t;const k=esc(q);return t.includes(k)?t.split(k).join(`<mark>${k}</mark>`):t}
function draw(){const q=$("q").value.trim();
 const L=D.map(x=>[x,match(x.title,q)]).filter(a=>a[1]).sort((a,b)=>b[1]-a[1]).map(a=>a[0]);
 $("n").textContent=q?`找到 ${L.length} 条`:`共 ${D.length} 条`;
 $("list").innerHTML=L.map(x=>`<div class="card ${cur==x.no?"on":""}" onclick="open_(${x.no})"><div class="no">#${x.no}</div>
  <div class="tt">${mark(x.title,q)}</div><div class="hk"><b>核心钩子</b>${esc(x.hook)}</div></div>`).join("")||`<div class="empty">没有找到标题匹配的剧情</div>`}
function fmtStory(s){return esc(s).replace(/([^\s。！？”"]{1,14})[：:](\s*)(“[^”]*”)/g,'<span class="say">$1：</span>$2$3')}
function open_(no){cur=no;const x=D.find(d=>d.no==no);draw();
 $("dr").innerHTML=`<div class="mask" onclick="close_()"></div><div class="drawer"><div class="dh"><h2>${esc(x.title)}</h2><span class="x" onclick="close_()">×</span></div>
 <div class="db"><div class="sec"><h4>核心钩子</h4><div class="hk"><b></b>${esc(x.hook)}</div></div>
 <div class="sec"><h4>标签</h4><div class="tags">${x.tags.map(t=>`<span class="tag">${esc(t)}</span>`).join("")}</div></div>
 <div class="sec"><h4>规格</h4><div class="kv"><span>时长:${esc(x.duration)}</span><span>比例:${esc(x.ratio)}</span><span>创建:${esc(x.created)}</span></div></div>
 <div class="sec"><h4>剧情详情</h4><div class="story">${fmtStory(x.story)}</div></div>
 ${x.cons?`<div class="sec"><h4>生成约束</h4><div class="cons">${esc(x.cons)}</div></div>`:""}</div></div>`}
function close_(){cur=null;$("dr").innerHTML="";draw()}
document.addEventListener("keydown",e=>{if(e.key=="Escape")close_()});draw();
</script></body></html>'''
out = HERE.parent / "viral_library.html"
out.write_text(HTML.replace("__DATA__", json.dumps(items, ensure_ascii=False).replace("</", "<\\/")).replace("__N__", str(len(items))), encoding="utf8")
print("ok", len(items), out.stat().st_size // 1024, "KB")
