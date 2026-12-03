"""快玩爆款库:读取素材洞察抓取结果(cand.json)和剧情整理结果(sum/*.json),生成 items.json 和 kuaiwan_library.html。"""
import json, re, glob, sys
from pathlib import Path
H = Path(__file__).parent
SRC = Path(sys.argv[1])  # 抓取目录,含 cand.json、sum/、tr/
G = json.load(open(SRC / 'cand.json', encoding='utf8'))
S = {}
for f in sorted(glob.glob(str(SRC / 'sum' / '*.json'))):
    S.update(json.load(open(f, encoding='utf8')))
LANG = {'en': '英语', 'ja': '日语', 'zh': '中文', 'es': '西班牙语', 'pt': '葡萄牙语', 'ar': '阿拉伯语', 'th': '泰语', 'tr': '土耳其语',
        'fr': '法语', 'id': '印尼语', 'ko': '韩语', 'de': '德语'}

def cn_title(vn, fn):
    parts = [p.strip() for p in re.split(r'-', vn or '') if p.strip()]
    for p in reversed(parts):
        p2 = re.sub(r'^[（(][^）)]*[）)]', '', p).strip()
        p2 = re.sub(r'^[（(][^）)]*[）)]', '', p2).strip()
        if re.search(r'[\u4e00-\u9fff]', p2) and not re.search(r'[\u3040-\u30ff]', p2):
            return p2
    return re.sub(r'\.mp4$', '', re.sub(r'^\[.*?\]_\d+-?', '', fn))

# 素材名里没有中文剧名的,按英文/日文原名翻译
TITLE_FIX = {'Reclaim What Was Once Hers': '离婚后，她夺回了一切', 'After the divorce': '离婚后，她夺回了一切',
             'He Raised My Rent': '他涨我房租，我家让他的商场关门', 'The Mature Billionaire': '富豪的小娇妻是最强幕后大佬',
             'Humiliated Me as the Mistress': '把我当小三羞辱，这场婚礼新娘缺席', 'ゴミ箱の捜索チラシ': '垃圾桶里的寻人传单，上面的人是我',
             'Six Months After My Funeral': '葬礼半年后，我回来了', 'Switched at Birth': '出生被调包，重生狼血归来',
             'The Thorn in His Rose': '他玫瑰上的刺', 'أبي، لقد وجدتُ': '爸爸，我终于找到回家的路了'}
# 台词识别时被误判语种、事后按英语重识别的条目
LANG_FIX = {'026': '英语', '047': '英语', '063': '英语', '082': '英语', '125': '英语', '126': '英语', '137': '英语',
            '141': '英语', '148': '英语', '176': '英语'}

out = []
for i, x in enumerate(G, 1):
    n = f'{i:03d}'
    if n not in S:
        continue
    s = S[n]; inf = x['info']
    m = re.match(r'\[(\d{8})-([^\]]+)\]', inf['name'])
    tr = SRC / 'tr' / f'{n}.json'
    lang = json.load(open(tr))['language'] if tr.exists() else ''
    title = cn_title(inf.get('video_name'), inf['name'])
    if not re.search(r'[\u4e00-\u9fff]', title) or re.search(r'[A-Za-z\u3040-\u30ff\u0600-\u06ff]{4,}', title):
        title = next((v for k, v in TITLE_FIX.items() if k in inf['name'] or k in (inf.get('video_name') or '')), title)
    out.append({'no': len(out) + 1, 'rank': i, 'id': inf['id'], 'title': title,
                'drama': inf.get('video_name', ''), 'file': re.sub(r'^\[\d{8}-[^\]]+\]_?', '', inf['name']), 'lang': LANG_FIX.get(n) or LANG.get(lang, lang or '未知'),
                'roi': float(x['roi'] or 0), 'spend': float(x['spend'] or 0), 'revenue': float(x['revenue'] or 0),
                'ctr': x['ctr'], 'purchase': x['purchase'], 'cpa': x['cpa'], 'created': inf['created_at'][:10],
                'tao': s['tao'],
                'hook': s['hook'], 'plot': s['summary'], 'video': inf['url'], 'thumb': inf.get('thumb_url', '')})
json.dump(out, open(H / 'items.json', 'w', encoding='utf8'), ensure_ascii=False)

HTML = r'''<!doctype html><html lang="zh"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Cache-Control" content="no-cache, no-store, must-revalidate"><title>快玩爆款库</title><style>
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
<div class="head"><h1>快玩爆款库</h1><span>快玩素材洞察 TikTok 前贴素材,按 ROI 从高到低,剧情套路去重后共 __N__ 条</span></div>
<div class="bar"><input id="q" placeholder="搜索剧名、套路或开头钩子,支持模糊匹配" oninput="draw()"><select id="t" onchange="draw()"><option value="">全部语言</option>__LANGS__</select><span class="n" id="n"></span></div>
<div class="grid" id="list"></div><div id="dr"></div>
<script>
const D=__DATA__;let cur=null;const $=i=>document.getElementById(i);
const esc=s=>String(s??"").replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
function match(t,q){if(!q)return 1;t=t.toLowerCase();q=q.toLowerCase();if(t.includes(q))return 2;let i=0;for(const c of t)if(c==q[i])i++;return i==q.length?1:0}
function mark(t,q){t=esc(t);if(!q)return t;const k=esc(q);return t.includes(k)?t.split(k).join(`<mark>${k}</mark>`):t}
const usd=v=>"$"+Number(v).toLocaleString("en-US",{maximumFractionDigits:2});
function draw(){const q=$("q").value.trim(),ty=$("t").value;
 const L=D.filter(x=>!ty||x.lang==ty).map(x=>[x,Math.max(match(x.title,q)*2,match(x.tao,q)*2,match(x.hook,q))]).filter(a=>a[1]).sort((a,b)=>q?b[1]-a[1]:0).map(a=>a[0]);
 $("n").textContent=(q||ty)?`找到 ${L.length} 条`:`共 ${D.length} 条`;
 $("list").innerHTML=L.map(x=>`<div class="card ${cur==x.no?"on":""}" onclick="open_(${x.no})"><div class="top"><span>#${x.no} · TikTok · ${esc(x.lang)}</span><span class="v">ROI ${x.roi.toFixed(2)}%</span></div>
  <div class="tt">${mark(x.title,q)}</div><div class="hk"><b>开头钩子</b>${mark(x.hook,q)}</div>
  <div class="ft"><span class="tag">${mark(x.tao,q)}</span><span class="tag m">消耗 ${usd(x.spend)}</span></div></div>`).join("")||`<div class="empty">没有找到匹配的素材</div>`}
function open_(n){cur=n;const x=D.find(d=>d.no==n);draw();
 $("dr").innerHTML=`<div class="mask" onclick="close_()"></div><div class="drawer"><div class="dh"><h2>#${x.no} ${esc(x.title)}</h2><span class="x" onclick="close_()">×</span></div>
 <div class="db"><div class="sec"><h4>开头钩子</h4><div class="hk"><b></b>${esc(x.hook)}</div></div>
 <div class="sec"><h4>剧情概要(前30秒)</h4><div class="story">${esc(x.plot)}</div></div>
 <div class="sec"><h4>剧情套路</h4><div class="kv"><span>${esc(x.tao)}</span></div></div>
 <div class="sec"><h4>投放数据</h4><div class="kv"><span>ROI ${x.roi.toFixed(2)}% · 筛选消耗 ${usd(x.spend)} · 营收 ${usd(x.revenue)}</span><span>CTR ${esc(x.ctr)}% · 购买 ${esc(x.purchase)} 次 · 购买成本 ${usd(x.cpa)}</span></div></div>
 <div class="sec"><h4>素材信息</h4><div class="kv"><span>素材ID:${esc(x.id)} · 语言:${esc(x.lang)}</span><span>所属短剧:${esc(x.drama)}</span><span>素材名称:${esc(x.file)}</span><span>创建日期:${esc(x.created)} · 创建人:${esc(x.creator)} · 指派人:${esc(x.assign)}</span></div></div>
 <div class="sec"><h4>视频</h4><a href="${esc(x.video)}" target="_blank" rel="noopener">打开素材视频</a></div></div></div>`}
function close_(){cur=null;$("dr").innerHTML="";draw()}
document.addEventListener("keydown",e=>{if(e.key=="Escape")close_()});draw();
</script></body></html>'''
langs = sorted({x['lang'] for x in out}, key=lambda l: -sum(1 for y in out if y['lang'] == l))
html = (HTML.replace('__N__', str(len(out))).replace('__LANGS__', ''.join(f'<option>{l}</option>' for l in langs))
        .replace('__DATA__', json.dumps(out, ensure_ascii=False)))
(H.parent / 'kuaiwan_library.html').write_text(html, encoding='utf8')
print(len(out), langs)
