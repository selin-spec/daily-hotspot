#!/usr/bin/env python3
"""把"数据测试"对话里的三部原片测试结果,整理成线上演示版"原片理解"的样例数据。
来源:
  /Users/mac/.kiro/crew/workspace/原片分析-原片理解测试三部.docx  (剧情概要、原片开头、角色表)
  /Users/mac/.kiro/crew/workspace/AI前贴_三部原片_前贴视频提示词_第六版测试.txt  (推荐爆款、3个版本、视频生成提示词)
  /Users/mac/.kiro/crew/workspace/原片理解测试_角色图/  (角色图)
输出:public_data/origin_samples.json 和 ../demo_assets/<样例编号>/角色图"""
import json, re
from pathlib import Path
from docx import Document
import cv2

W = Path("/Users/mac/.kiro/crew/workspace")
HERE = Path(__file__).parent
ASSETS = HERE.parent / "demo_assets"

SAMPLES = [
    {"id": "o1dragon", "label": "龙向她低头", "name": "《龙向她低头》片段1.mp4", "duration": 921,
     "imgs": {"A": "cap_1_solis", "B": "cap_1_vandis", "C": "cap_1_grey", "D": "cap_1_father", "E": "cap_1_raphael"}},
    {"id": "o2queen", "label": "无标题原片(output_0)", "name": "output_0.mp4", "duration": 902,
     "imgs": {"A": "cap_2_ria", "B": "cap_2_mila", "C": "cap_2_tristan", "D": "cap_2_tessa"}},
    {"id": "o3heiress", "label": "抱歉,前夫先生", "name": "《抱歉,前夫先生,你的豪门妻子已离开》片段1.mp4", "duration": 942,
     "imgs": {"A": "cap_3_seraphina", "B": "cap_3_carter", "C": "cap_3_isabella", "D": "cap_3_eleanor"}},
]

# ---------- 原片分析文档
doc = Document(W / "原片分析-原片理解测试三部.docx")
paras = [p.text.strip() for p in doc.paragraphs]
summaries = [paras[i + 1] for i, t in enumerate(paras) if t == "剧情概要"]
role_tables = [t for t in doc.tables if t.rows[0].cells[0].text.strip() == "编号"]
open_tables = [t for t in doc.tables if t.rows[0].cells[0].text.strip() == "项目"]

# ---------- 第六版测试文本
txt = (W / "AI前贴_三部原片_前贴视频提示词_第六版测试.txt").read_text(encoding="utf8")
parts = re.split(r"#{20,}\n第[一二三]部[^\n]*\n#{20,}\n", txt)[1:]


def field(block, name):
    m = re.search(rf"^{name}[::](.*)$", block, re.M)
    return m.group(1).strip() if m else ""


def parse_part(p):
    opening = field(p, r"原片第一场戏(?:\(前贴落点\))?")
    hooks = []
    rec = p.split("【推荐爆款】", 1)[1].split("=" * 20, 1)[0]
    for m in re.finditer(r"^\d\.\s*#(\d+)\s*(.+)\n\s*吸引点[::](.+)(?:\n\s*换掉的内容[::](.+))?", rec, re.M):
        hooks.append({"id": int(m.group(1)), "hook": m.group(2).strip(), "title": m.group(2).strip(),
                      "highlight": m.group(3).strip(), "conflict": (m.group(4) or "").strip(), "reason": ""})
    vers = []
    for m in re.finditer(r"={20,}\n(版本[一二三])[::](.+?)\n={20,}\n(.*?)(?=\n={20,}\n版本|\Z)", p, re.S):
        name, title, body = m.group(1), m.group(2).strip(), m.group(3)
        prompt = body.split("【视频生成提示词】", 1)[1]
        prompt = prompt.split("\n剪辑接原片", 1)[0].strip()
        used = sorted(set(re.findall(r"@([A-E])", prompt)))
        vers.append({"版本名称": name, "标题钩子": title, "使用的爆款": field(body, "使用的爆款"),
                     "保留的吸引点": field(body, "保留的吸引点"), "换掉的内容": field(body, "换掉的内容"),
                     "故事梗概": field(body, "一句话剧情"), "爽点": field(body, "吸引人的点"),
                     "炸裂手法": field(body, "炸裂手法"), "与原片的差异": field(body, "与原片的差异"),
                     "剪辑接原片": field(body, "剪辑接原片"), "生成风险": field(body, "生成风险"),
                     "出场角色": used, "视频生成提示词": prompt, "脚本节拍": []})
    return opening, hooks, vers


out = []
for i, s in enumerate(SAMPLES):
    opening, hooks, vers = parse_part(parts[i])
    assert len(vers) == 3 and len(hooks) == 3, (s["id"], len(vers), len(hooks))
    d = ASSETS / s["id"]; d.mkdir(parents=True, exist_ok=True)
    roles = []
    for r in role_tables[i].rows[1:]:
        code, name, pos, persona = [c.text.strip() for c in r.cells]
        img = ""
        if code in s["imgs"]:
            im = cv2.imread(str(W / "原片理解测试_角色图" / (s["imgs"][code] + ".png")))
            h, w = im.shape[:2]; k = 480 / max(h, w)
            cv2.imwrite(str(d / f"{code}.jpg"), cv2.resize(im, (int(w * k), int(h * k))), [cv2.IMWRITE_JPEG_QUALITY, 85])
            img = f"demo_assets/{s['id']}/{code}.jpg"
        roles.append({"code": code, "name": name, "pos": f"{pos.split('(')[0]}·{name.split('·')[0]}", "persona": persona, "img": img})
    out.append({"id": s["id"], "label": s["label"], "meta": {"name": s["name"], "duration": s["duration"], "width": 720, "height": 1280,
                "has_audio": True, "model": "seedance 2.0", "seconds": 15, "mode": "origin"},
                "analysis": {"一句话剧情": summaries[i], "原片开头": opening, "衔接点": []},
                "roles": roles, "hooks": hooks, "creative": vers})
    print(s["label"], "| 角色", len(roles), "| 版本", [v["标题钩子"][:10] for v in vers], "| 出场", [v["出场角色"] for v in vers])
(HERE / "public_data" / "origin_samples.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf8")
