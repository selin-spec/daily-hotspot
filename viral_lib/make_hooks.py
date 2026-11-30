#!/usr/bin/env python3
"""为爆款剧情库的每条剧情提炼"核心钩子"(一句话,前贴开头最抓人的设定或反转)。
分批调用本机 kiro-cli,结果写到 hooks.json;已有结果的条目跳过,可以中断后重跑。"""
import json, sys, time
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parents[1] / "qiantie_app"))
import llm  # noqa: E402

BATCH = 50
P = """你是短剧投放素材编辑。下面是若干条已跑量的爆款前贴剧情。请为每一条提炼一句"核心钩子"。

核心钩子的要求:
1. 一句话,18到32个字,说清这条前贴最抓人的地方:谁、遇到了什么离奇设定或预警、会带来什么反转或爽点。
   例如:"河里巨蛇现身预警:今晚必须偷偷卖猪,猪瘟马上就来"。
2. 只依据剧情内容,不编造;不出现真实人名、公司、地名;角色用身份称呼(如:落魄男子、穿校服的女生)。
3. 不重复标题原话,要比标题更具体、更有悬念。

剧情列表(每条:编号 | 标题 | 剧情):
{{列表}}

只输出一份JSON,放在 <<<JSON 和 JSON>>> 之间,条数必须和输入一致:
<<<JSON
{"钩子": [{"编号": 1, "核心钩子": ""}]}
JSON>>>
"""

stories = json.load(open(HERE / "stories.json", encoding="utf8"))
out_f = HERE / "hooks.json"
done = json.load(open(out_f, encoding="utf8")) if out_f.exists() else {}
todo = [x for x in stories if str(x["no"]) not in done]
print("待处理", len(todo), "条", flush=True)
for i in range(0, len(todo), BATCH):
    part = todo[i:i + BATCH]
    lines = "\n".join(f"{x['no']} | {x['title']} | {x['story'][:420].replace(chr(10), ' ')}" for x in part)
    for attempt in range(3):
        try:
            r = llm.ask(llm.fill(P, 列表=lines), HERE, timeout=900)
            got = {str(h["编号"]): h["核心钩子"].strip() for h in r.get("钩子", []) if h.get("核心钩子")}
            break
        except Exception as e:
            print("  重试", attempt + 1, str(e)[:80], flush=True); time.sleep(3)
    else:
        print("  这一批失败,跳过", part[0]["no"], flush=True); continue
    for x in part:
        if str(x["no"]) in got:
            done[str(x["no"])] = got[str(x["no"])]
    out_f.write_text(json.dumps(done, ensure_ascii=False, indent=1), encoding="utf8")
    print(f"  {part[0]['no']}-{part[-1]['no']} 完成,累计 {len(done)}/{len(stories)}", flush=True)
print("全部完成", len(done))
