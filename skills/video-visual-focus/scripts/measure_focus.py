#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""量视觉重心：每个镜头里最抓眼的东西在画面的什么位置，离字幕有多远。

    python3 measure_focus.py video.mp4 shots.json [--out 输出目录]
    python3 measure_focus.py video.mp4 --auto [--step 2.0]        # 没有镜头表时，按固定间隔切段

需要 ffmpeg / ffprobe、numpy、Pillow。默认字幕在画面底部。

做法：整片按每秒 4 帧缩小。每个像素的“抓眼程度”= 局部对比（亮度和它周围一大片的平均亮度差多少）
  + 鲜艳又亮的颜色 + 动得多（和上一帧差多少，动的东西最抓眼）。只留每帧最抓眼的 12% 像素，算它们的重心。
  字幕那一条和 --ignore 指定的常驻小标不算。一个镜头取中段的帧求平均。
报出来的：带字幕的镜头里，重心高于 --high（默认 40%）的，或上面三分之一占了一半以上的；
  横向偏出中线 15% 以上的另标“偏到角上”。出一张总览图：红十字是量到的重心，绿线是上三分之一。
它是筛子，不是死线：报出来的逐个看图。远景、空镜、重点本来就在中部的放过；要读的牌子挂在顶上或角上的要改。
"""
import argparse, json, os, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ap = argparse.ArgumentParser(description='量视觉重心')
ap.add_argument('video'); ap.add_argument('shots', nargs='?')
ap.add_argument('--auto', action='store_true', help='没有镜头表：按 --step 秒切段，每段都当作带字幕')
ap.add_argument('--step', type=float, default=2.0)
ap.add_argument('--out', default='.')
ap.add_argument('--subtitle-band', default='0.78,1.0', help='字幕所在的横条，占画面高度的比例：上沿,下沿')
ap.add_argument('--ignore', action='append', default=[], help='不算的区域 x0,y0,x1,y1（比例），可给多个；用于角上的常驻小标')
ap.add_argument('--high', type=float, default=40.0, help='重心高于这个百分比就报（0 是顶，100 是底）')
ap.add_argument('--fps', type=int, default=4)
a = ap.parse_args()
os.makedirs(a.out, exist_ok=True)

pr = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height:format=duration',
                                '-of', 'json', a.video], capture_output=True, text=True).stdout)
vw, vh, dur = pr['streams'][0]['width'], pr['streams'][0]['height'], float(pr['format']['duration'])
sc = 320 / max(vw, vh); W, H = int(vw * sc) // 2 * 2, int(vh * sc) // 2 * 2
FPS = a.fps

if a.shots:
    d = json.load(open(a.shots, encoding='utf-8')); shots = d['shots'] if isinstance(d, dict) else d
elif a.auto:
    n = int(dur // a.step); shots = [dict(id=i + 1, start=i * a.step, end=min((i + 1) * a.step, dur), subtitle='-') for i in range(n)]
else:
    ap.error('给镜头表，或者加 --auto')

raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', a.video, '-vf', f'fps={FPS},scale={W}:{H}', '-pix_fmt', 'rgb24', '-f', 'rawvideo', '-'],
                     capture_output=True).stdout
fr = np.frombuffer(raw, dtype=np.uint8).reshape(-1, H, W, 3)
LUM = np.array([.299, .587, .114], np.float32)
def blur(x, r=max(W, H) // 23):
    return np.asarray(Image.fromarray((x * 255).clip(0, 255).astype(np.uint8)).filter(ImageFilter.BoxBlur(r)), dtype=np.float32) / 255
mask = np.ones((H, W), np.float32)
b0, b1 = [float(v) for v in a.subtitle_band.split(',')]; mask[int(H * b0):int(H * b1), :] = 0
for reg in a.ignore:
    x0, y0, x1, y1 = [float(v) for v in reg.split(',')]; mask[int(H * y0):int(H * y1), int(W * x0):int(W * x1)] = 0
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
def sal(i):
    p = fr[i].astype(np.float32) / 255; L = p @ LUM
    s = np.abs(L - blur(L)) + .3 * (p.max(2) - p.min(2)) * L
    if i > 0: s += 1.5 * np.abs(L - (fr[i - 1].astype(np.float32) / 255) @ LUM)
    s *= mask; th = np.quantile(s[mask > 0], .88); return np.where(s >= th, s, 0)

NOSUB = ('title', 'end', 'card')
rows, bad = [], []
for k, r in enumerate(shots):
    t0, t1 = float(r['start']), float(r['end']); i0, i1 = int((t0 + .35 * (t1 - t0)) * FPS), int((t1 - .12) * FPS)
    idx = [i for i in range(i0, max(i1, i0 + 1) + 1) if 0 < i < len(fr)]
    if not idx: continue
    S = sum(sal(i) for i in idx); tot = S.sum()
    if tot <= 0: continue
    cy, cx = float((S * yy).sum() / tot / H * 100), float((S * xx).sum() / tot / W * 100); top = float(S[:H // 3].sum() / tot * 100)
    has = bool(r.get('subtitle')) and r.get('kind') not in NOSUB
    row = dict(id=r.get('id', k + 1), t=round(t0, 1), kind=r.get('kind', ''), subtitle=r.get('subtitle', ''), cy=round(cy, 1), cx=round(cx, 1),
               top=round(top, 1), frame=idx[len(idx) // 2], corner=abs(cx - 50) > 15, flag=bool(has and (cy < a.high or top > 50)))
    rows.append(row)
    if row['flag']: bad.append(row)

sub = [d for d in rows if d['subtitle'] and d['kind'] not in NOSUB]
if not sub: raise SystemExit('没有带字幕的镜头可量')
print(f'{len(rows)} 个镜头，其中带字幕的 {len(sub)} 个；重心高度的中位数 {np.median([d["cy"] for d in sub]):.0f}%'
      f'（0% 是顶，100% 是底；字幕在 {b0 * 100:.0f}%–{b1 * 100:.0f}%）')
print(f'重心高于 {a.high:.0f}% 或上三分之一占一半以上的：{len(bad)} 个（占带字幕镜头的 {len(bad) / len(sub) * 100:.0f}%）。'
      '逐个看图：重点在中部的放过，和字幕拉成对角、要读的字挂在最顶上的要改')
for d in bad:
    print(f'  镜 {d["id"]:>3} {int(d["t"] // 60)}:{d["t"] % 60:04.1f}  重心 {d["cy"]:.0f}%（横向 {d["cx"]:.0f}%）  上三分之一占 {d["top"]:.0f}%  '
          f'{"偏到角上  " if d["corner"] else ""}{d["subtitle"][:18]}')
json.dump(rows, open(os.path.join(a.out, 'focus.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
if bad:
    cols = 5 if W >= H else 8; n = len(bad)
    sheet = Image.new('RGB', (cols * W, ((n + cols - 1) // cols) * (H + 18)), '#111'); dr = ImageDraw.Draw(sheet)
    for k, d in enumerate(bad):
        x0, y0 = (k % cols) * W, (k // cols) * (H + 18); sheet.paste(Image.fromarray(fr[d['frame']]), (x0, y0))
        dr.line([(x0, y0 + H / 3), (x0 + W, y0 + H / 3)], fill='#3ddc97', width=1)
        px, py = x0 + d['cx'] / 100 * W, y0 + d['cy'] / 100 * H
        dr.line([(px - 12, py), (px + 12, py)], fill='#ff4d4d', width=2); dr.line([(px, py - 12), (px, py + 12)], fill='#ff4d4d', width=2)
        dr.text((x0 + 4, y0 + H + 3), f'{d["id"]}  {int(d["t"] // 60)}:{d["t"] % 60:04.1f}  {d["cy"]:.0f}%', fill='#ddd')
    p = os.path.join(a.out, 'focus_flagged.jpg'); sheet.save(p, quality=88); print('总览：', p)
