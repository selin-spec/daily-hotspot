"""生成提示词历史版本 prompt_history.json:从 index.html 的 git 历史里,取出提示词栏目每一次的内容。
每个提示词一个列表(从旧到新),内容和上一版完全相同的不重复记。
用法: python3 demo/build_prompt_history.py        (在 hotspot 目录下运行,会重写 prompt_history.json)
以后提示词有改动,发布前重新运行一次即可(会自动补上新版本,更新说明取自提交说明,可用 NOTE 环境变量覆盖)。"""
import json, re, subprocess, os
from pathlib import Path
H = Path(__file__).parent.parent

def git(*a):
    return subprocess.run(['git', *a], cwd=H, capture_output=True, text=True).stdout

def prompts_at(rev):
    t = git('show', f'{rev}:index.html') if rev != 'WORK' else (H / 'index.html').read_text(encoding='utf8')
    m = re.search(r'const DEMO=(.*);\n', t)
    if not m:
        return None
    try:
        return json.loads(m.group(1)).get('prompts')
    except Exception:
        return None

# 当前提示词栏目的 7 个条目,和它们在更早版本里的叫法
G1, G2, G3 = '原片理解|', '爆款复刻|', '短剧高光钩子库|'
CUR = {
    G1 + '1 分析原片(两个流程共用)': [['P-A'], ['1 分析原片']],
    G1 + '2 推荐爆款剧情并生成3个创作思路': [['P-R', 'P-C'], ['3 推荐钩子', '4 生成3个前贴创作思路'], ['3 推荐钩子并生成3个创作思路'], ['2 推荐爆款剧情', '3 生成3个创作思路'], ['2 推荐爆款剧情并生成3个创作思路']],
    G1 + '3 生成前贴视频提示词': [['P-P'], ['5 生成前贴视频提示词'], ['4 生成前贴视频提示词'], ['3 生成前贴视频提示词']],
    G2 + '1 分析原片(同原片理解第1步)': [['P-A'], ['1 分析原片']],
    G2 + '2 分析爆款视频剧情': [['P-V'], ['2 分析爆款视频剧情']],
    G2 + '3 生成前贴视频提示词': [['P-B'], ['3 生成前贴视频提示词']],
    G3 + '生成钩子库(每天定时)': [['2 生成钩子库'], ['生成钩子库']],
}

def find(P, part, group):
    """在某一版的提示词里找名字包含 part 的条目;group 限定所属栏目前缀(旧版没有栏目前缀时不限)。"""
    hits = []
    for k, v in P.items():
        grp, _, name = k.partition('|')
        if not name:
            name, grp = grp, ''
        if part in name and (not grp or group in (grp + '|')):
            hits.append((k, v))
    return hits

def collect(P, key):
    """取出某个当前条目在这一版里的内容(旧版拆成两个提示词的,合在一起并写明各自名称)。"""
    group = key.split('|')[0] + '|'
    hook = key.startswith(G3)
    for combo in CUR[key]:
        got = []
        for part in combo:
            if part.startswith('P-'):
                h = [x for x in P.items() if x[0].split('|')[-1].startswith(part)]
            else:
                h = [x for x in P.items() if '|' in x[0] and x[0].split('|', 1)[1].startswith(part) and (hook or x[0].startswith(group))]
            if not h:
                break
            got.append(h[0])
        else:
            if len(got) == 1:
                return got[0][1]
            return '\n\n'.join(f'==== {k.split("|")[-1]} ====\n{v}' for k, v in got)
    return None

revs = git('log', '--format=%h|%ad|%s', '--date=format:%m-%d %H:%M', '--reverse', '--', 'index.html').strip().split('\n')
hist = {k: [] for k in CUR}
for line in revs:
    rev, when, msg = line.split('|', 2)
    P = prompts_at(rev)
    if not P:
        continue
    for k in CUR:
        txt = collect(P, k)
        if txt and (not hist[k] or hist[k][-1]['text'] != txt):
            hist[k].append({'time': when, 'note': re.sub(r'^线上演示版[::]\s*', '', msg), 'text': txt})
# 当前工作区里还没提交的改动
P = prompts_at('WORK')
for k in CUR:
    txt = P and collect(P, k)
    if txt and hist[k] and hist[k][-1]['text'] != txt:
        hist[k].append({'time': '未发布', 'note': os.environ.get('NOTE', '最新修改'), 'text': txt})
for k, v in hist.items():
    if v:
        v[0]['note'] = '最早的版本'
(H / 'prompt_history.json').write_text(json.dumps(hist, ensure_ascii=False), encoding='utf8')
for k, v in hist.items():
    print(k, [(x['time'], len(x['text'])) for x in v])
