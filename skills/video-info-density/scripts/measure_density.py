#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""量信息密度：哪几个镜头、哪几段“观众要读懂的东西”太挤，照现在的速度看不过来。

只读镜头表，不看画面，不用渲染，一两秒出结果。

    python3 measure_density.py shots.json [--terms 行话表.txt] [--out 输出目录]

它是筛子，不是裁判：报出来的逐个看，是气氛字、观众早就懂的，在那个镜头上写 "den": 0 放过。

怎么算（只看正文：片名之前的钩子、片名、片尾、卡片、蒙太奇不算）：
  一、挤的镜头。一个镜头记几分：
      字幕里：两个以上要比的数（年月日、岁数、钟点不算）+1；是因果的一步 +1；有全片第一次出现的行话 +1。
      画面说明里：要读的东西（引号里的字、数）两处以上 +1，四处以上再 +1。
          只有字幕本身也带分、或者画面是图表类时才算，否则当气氛字。
      2 分以上、镜头又不到 --min-read 秒的，报出来。
  二、密的段。字幕里带数、带行话或者是因果一步的镜头叫“带信息的”。
      连着 --window 个镜头里有 --need 个以上带信息、又都是短镜头，这一段就是密的。
  三、总账。挤的各加一个镜头的时间、密的段每四个镜头加一个，占全片多少；超过 --budget 就提醒。

镜头上可以手标，手标优先：
  "den": 0  放过        "den": 1  这句观众要想一下（筛子没认出来的）        "den": 2  挤，一定要处理
  "read": N 画面里要读懂的有 N 处（画面说明数不准时写）
"""
import argparse, json, os, re, statistics

ap = argparse.ArgumentParser(description='量信息密度（只读镜头表）')
ap.add_argument('shots')
ap.add_argument('--terms', help='行话表，一行一个词；按这条片的题材现写')
ap.add_argument('--out', help='输出目录，写 density.json')
ap.add_argument('--min-read', type=float, default=2.2, help='短于这么多秒的镜头才算“来不及读”')
ap.add_argument('--window', type=int, default=8)
ap.add_argument('--need', type=int, default=6)
ap.add_argument('--budget', type=float, default=0.10, help='因密度加出来的时长占全片的上限')
a = ap.parse_args()

data = json.load(open(a.shots, encoding='utf-8'))
shots = data['shots'] if isinstance(data, dict) else data
for i, s in enumerate(shots):
    s.setdefault('id', i + 1)
    if 'dur' not in s:
        s['dur'] = float(s['end']) - float(s['start'])
terms = [t.strip() for t in open(a.terms, encoding='utf-8') if t.strip()] if a.terms else []

UNIT = r'(?:万亿|亿|万|千|百|%|％|点|倍|成|张|块|元|美元|港元|日元|英镑|欧元|股|手|家|只|人|个|次|格|k|K|M|B|x|px|ms|GB|MB)?'
TIME = re.compile(r'\d+\s*点\s*(?:\d+\s*分|半|整)|(?:凌晨|早上|上午|中午|下午|晚上|夜里)\s*\d+\s*点'
                  r'|\d+\s*(?:年代|年|月|日|号|岁|周年|世纪|小时|分钟|秒|点钟)'
                  r'|\b(?:1[5-9]|20)\d\d\b|\b\d{1,2}:\d{2}\b|\b\d+\s*(?:years?|months?|days?|hours?|minutes?|seconds?)(?:\s+old)?\b', re.I)
def qty(s):
    """要读的数；年月日、岁数、钟点不算。"""
    s = TIME.sub('', s)
    return (re.findall(r'[+\-−]?\d[\d,\.]*\s*' + UNIT, s)
            + re.findall(r'百分之[一二三四五六七八九十百]+|[一二三四五六七八九十两]成|[一二三四五六七八九十两百千万]+倍', s))
REL = re.compile(r'每.{1,8}[，,].{0,8}(?:就|赚|亏|涨|跌|多|少)|了[，,].{0,10}就|[越愈].{1,8}[越愈]|因为|所以|于是.{0,4}就|等于|相当于'
                 r'|意味着|也就是|换\s*\d|才能|只要|只能|必须|不得不|导致|取决于'
                 r'|\b(?:because|therefore|so that|which means|as a result|the more .{1,30} the (?:more|less)|if .{1,40} then|leads? to|depends on)\b', re.I)
CHART = re.compile(r'图|表盘|刻度|曲线|走势|蓝图|标尺|指针|仪表|计数牌|公式|箭头|流程|坐标|柱|报价|榜|账本|账单|代码|步骤'
                   r'|\b(?:chart|graph|diagram|axis|gauge|table|formula|arrow|flow|counter|label|code|steps?)\b', re.I)
QUOTE = re.compile(r'“[^”]{1,40}”|「[^」]{1,40}」|"[^"]{1,40}"')
SKIP = {'hook', 'title', 'end', 'card', 'montage', 'empty'}

def has_term(t, x):
    return (x.lower() in t.lower())

ti = next((i for i, s in enumerate(shots) if s.get('kind') == 'title'), -1)
seen = set(x for s in shots[:max(ti, 0)] for x in terms if has_term(s.get('subtitle') or '', x))
res = []
for i, s in enumerate(shots):
    t, pic, why = s.get('subtitle') or '', s.get('visual') or '', []
    if i <= ti or s.get('kind') in SKIP or not t:
        res.append(dict(s=s, score=0, why=[], info=False, skip=True)); continue
    nq = len(qty(t)); rel = bool(REL.search(t)); term = [x for x in terms if has_term(t, x)]
    if nq >= 2: why.append('两个数')
    if rel: why.append('因果的一步')
    new = [x for x in term if x not in seen]; seen.update(new)
    if new: why.append('新词“' + new[0] + '”')
    n = s['read'] if 'read' in s else len(QUOTE.findall(pic)) + len(qty(QUOTE.sub('', pic)))
    pic_counts = n >= 2 and (why or CHART.search(pic) or 'read' in s)
    if pic_counts: why.append(f'画面里要读 {n} 处')
    score = len(why) + (1 if n >= 4 and pic_counts else 0); info = bool(nq or rel or term)
    if 'den' in s:
        score = {0: 0, 1: max(score, 1), 2: max(score, 2)}.get(int(s['den']), score)
        why = (why or ['手标']) if score else []; info = bool(score)
    res.append(dict(s=s, score=score, why=why, info=info, skip=False))

short = lambda x: x['s']['dur'] < a.min_read
tight = [x for x in res if x['score'] >= 2 and short(x)]
segs = []
for i in range(len(res) - a.window + 1):
    if sum(1 for x in res[i:i + a.window] if x['info'] and short(x)) >= a.need:
        if segs and i <= segs[-1][1]: segs[-1][1] = i + a.window - 1
        else: segs.append([i, i + a.window - 1])
for g in segs:                                   # 两头不带信息的镜头不算进这一段
    while not res[g[0]]['info']: g[0] += 1
    while not res[g[1]]['info']: g[1] -= 1

body = [x for x in res if not x['skip']]
total = sum(s['dur'] for s in shots)
avg = statistics.mean(x['s']['dur'] for x in body) if body else 0
chars = sum(len(re.sub(r'[\s\W]', '', x['s'].get('subtitle') or '')) for x in res)
def tm(s):
    t = float(s.get('start', 0)); return f'{int(t // 60)}:{t % 60:04.1f}'

L = [f'正文 {len(body)} 个镜头（平均 {avg:.1f} 秒），全片 {total:.0f} 秒，每分钟约 {chars / max(total, 1) * 60:.0f} 字：'
     f'挤的镜头 {len(tight)} 个，密的段 {len(segs)} 处。报出来的逐个看；是气氛字、观众早就懂的，写 "den": 0 放过']
if tight:
    L.append('挤的镜头（先减画面里这一句用不上的字，再多给一个镜头的时间，或拆成两句）：')
    for x in tight:
        L.append(f'  镜 {x["s"]["id"]:>3} {tm(x["s"])} {x["s"]["dur"]:.1f}s  {"、".join(x["why"])}  ｜{x["s"]["subtitle"]}')
add = 0; inseg = set()
if segs:
    L.append('密的段（挑画面换了新东西、要比数的那几步多给时间，或每三四步插一个不带新东西的镜头；不用每步都加）：')
    for g0, g1 in segs:
        xs = res[g0:g1 + 1]; k = max(len(xs) // 4, sum(1 for x in xs if x in tight)); add += k; inseg.update(id(x) for x in xs)
        L.append(f'  镜 {xs[0]["s"]["id"]}–{xs[-1]["s"]["id"]}（{tm(xs[0]["s"])} 起，{sum(x["s"]["dur"] for x in xs):.0f} 秒）'
                 f'{len(xs)} 个镜头里 {sum(1 for x in xs if x["info"])} 个带信息：'
                 f'{xs[0]["s"]["subtitle"]} …… {xs[-1]["s"]["subtitle"]}　建议加 {k} 个镜头的时间上下')
add += sum(1 for x in tight if id(x) not in inseg)
if add:
    sec = add * avg; share = sec / max(total, 1)
    L.append(f'总账：照上面的建议要加约 {sec:.0f} 秒，是全片的 {share * 100:.0f}%。'
             + (f'超过 {a.budget * 100:.0f}% 了：先减画面里的字、砍知识点，不要全靠加时长。' if share > a.budget
                else f'在 {a.budget * 100:.0f}% 以内，可以加。'))
print('\n'.join(L))
if a.out:
    os.makedirs(a.out, exist_ok=True)
    json.dump(dict(shots=[dict(id=x['s']['id'], dur=round(x['s']['dur'], 2), score=x['score'], info=x['info'], why=x['why'],
                               subtitle=x['s'].get('subtitle', '')) for x in res],
                   tight=[x['s']['id'] for x in tight],
                   segments=[[res[g0]['s']['id'], res[g1]['s']['id']] for g0, g1 in segs]),
              open(os.path.join(a.out, 'density.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
