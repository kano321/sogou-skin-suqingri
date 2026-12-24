# -*- coding: utf-8 -*-
"""素晴日主题搜狗输入法皮肤 - 素材生成脚本"""
import os
import numpy as np
from PIL import Image, ImageFilter, ImageDraw, ImageFont

BASE = r'E:/搜狗皮肤/SogouImeSkinEditor/素晴日皮肤'
SRC = os.path.join(BASE, 'source')
OUT = os.path.join(BASE, 'output')
os.makedirs(OUT, exist_ok=True)

logo_raw = Image.open(os.path.join(SRC, 'logo_raw.jpg')).convert('RGB')
main_raw = Image.open(os.path.join(SRC, 'main_visual_raw.jpg')).convert('RGB')
char_raw = Image.open(os.path.join(SRC, 'character_raw.jpg')).convert('RGB')
vert_raw = Image.open(os.path.join(SRC, 'vertical_bg_raw.jpg')).convert('RGB')

# ---------- 1. 自动取色 ----------
arr = np.array(main_raw).astype(float)
r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
lum = 0.299 * r + 0.587 * g + 0.114 * b
sat = arr.max(axis=2) - arr.min(axis=2)

def median_of(mask, default):
    v = arr[mask]
    if len(v) < 50:
        return np.array(default, dtype=float)
    return np.median(v, axis=0)

sky_mask = (b > r + 55) & (b > 100) & (lum > 40) & (lum < 190)
deep_blue = median_of(sky_mask & (lum < 105), [6, 64, 140])
mid_blue = median_of(sky_mask & (lum >= 105) & (lum < 155), [12, 110, 200])
light_blue = median_of(sky_mask & (lum >= 155), [95, 180, 235])
cloud = median_of((lum > 215) & (sat < 30), [242, 249, 255])
dark = median_of(lum < 45, [18, 26, 40])

def hexc(c):
    return '#%02X%02X%02X' % tuple(int(round(x)) for x in c)

def bgr(c):
    rr, gg, bb = (int(round(x)) for x in c)
    return '0x%02x%02x%02x' % (bb, gg, rr)

def mix(c1, c2, t):
    return np.array(c1) * (1 - t) + np.array(c2) * t

C_DEEP = deep_blue
C_MID = mid_blue
C_LIGHT = light_blue
C_CLOUD = cloud
C_DARK = dark
# 深色文字配色：适配纯白横排与浅蓝白竖排（搜狗文字颜色为全局配置）
C_PY = np.array([62, 95, 130], dtype=float)         # #3E5F82 加深蓝灰拼音
C_FIRST = np.array([0, 93, 184], dtype=float)      # #005DB8 主题蓝首候选
C_WHITE = np.array([27, 42, 58], dtype=float)      # #1B2A3A 深墨蓝候选词
C_HINT = np.array([90, 126, 158], dtype=float)     # #5A7E9E 加深提示
C_SEP = np.array([197, 216, 234], dtype=float)     # #C5D8EA 分隔线

with open(os.path.join(OUT, 'palette.txt'), 'w', encoding='utf-8') as f:
    f.write('素晴日 ～不連続存在～ 皮肤配色（从 main_visual.png 自动取色）\n')
    f.write('深空蓝   sky_deep       %s\n' % hexc(C_DEEP))
    f.write('晴空蓝   sky_mid        %s\n' % hexc(C_MID))
    f.write('亮天蓝   sky_light      %s\n' % hexc(C_LIGHT))
    f.write('云白     cloud_white    %s\n' % hexc(C_CLOUD))
    f.write('裙影黑   dress_dark     %s\n' % hexc(C_DARK))
    f.write('拼音串   pinyin_color   %s  (%s)\n' % (hexc(C_PY), bgr(C_PY)))
    f.write('首候选   first_color    %s  (%s)\n' % (hexc(C_FIRST), bgr(C_FIRST)))
    f.write('候选词   zhongwen_color %s  (%s)\n' % (hexc(C_WHITE), bgr(C_WHITE)))
    f.write('提示     comphint_color %s  (%s)\n' % (hexc(C_HINT), bgr(C_HINT)))
    f.write('分隔线   separator      %s  (%s)\n' % (hexc(C_SEP), bgr(C_SEP)))
print('PALETTE:', hexc(C_DEEP), hexc(C_MID), hexc(C_LIGHT), hexc(C_CLOUD), hexc(C_DARK))

# ---------- 2. 抠出标题文字 ----------
roi = np.array(logo_raw.crop((140, 60, 660, 265))).astype(float)
rr, gg, bb = roi[:, :, 0], roi[:, :, 1], roi[:, :, 2]
rlum = 0.299 * rr + 0.587 * gg + 0.114 * bb
rsat = roi.max(axis=2) - roi.min(axis=2)

# 只保留高饱和蓝字与深色描边/黑条，彻底去除浅蓝雾气背景
blue_strength = np.clip((bb - rr - 30) / 75.0, 0, 1) * np.clip((bb - 95) / 70.0, 0, 1)
dark_strength = np.clip((125 - rlum) / 70.0, 0, 1)
alpha = np.maximum(blue_strength, dark_strength) * 255

# 黑条区域整体保留（含其中的白字）
bar_mask = (roi.max(axis=2) < 65)
bar_rows = np.where(bar_mask.sum(axis=1) > 120)[0]
if len(bar_rows):
    y0, y1 = int(bar_rows.min()), int(bar_rows.max()) + 1
    bar_cols = np.where(bar_mask[y0:y1].sum(axis=0) > 0)[0]
    x0, x1 = int(bar_cols.min()), int(bar_cols.max()) + 1
    alpha[y0:y1, x0:x1] = 255
    print('LOGO BAR:', (x0, y0, x1, y1))

alpha[alpha < 45] = 0
core = Image.fromarray(alpha.astype(np.uint8))
# 闭运算补上蓝字内部的高光空洞
core = core.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.MinFilter(3))
alpha = np.array(core).astype(float)
# 白色描边：主体膨胀 3px 范围内，接近白色的像素设为不透明白色
halo = np.array(core.filter(ImageFilter.MaxFilter(7))).astype(float) / 255.0
white_px = (rlum > 205) & (rsat < 45)
out = np.zeros((roi.shape[0], roi.shape[1], 4), dtype=np.uint8)
out[:, :, :3] = np.clip(roi, 0, 255).astype(np.uint8)
out[:, :, 3] = np.clip(alpha, 0, 255).astype(np.uint8)
stroke = (halo > 0.5) & white_px & (alpha < 100)
out[stroke, :3] = [255, 255, 255]
out[stroke, 3] = 255
logo_cut = Image.fromarray(out, 'RGBA')
bbox = logo_cut.getbbox()
logo_cut = logo_cut.crop(bbox)
logo_cut.save(os.path.join(OUT, 'logo_cut.png'))
print('LOGO CUT:', logo_cut.size)

# ---------- 3. 字体 ----------
def find_font(size, bold=False):
    names = ['msyhbd.ttc', 'msyh.ttc', 'simhei.ttf', 'simsun.ttc'] if bold else ['msyh.ttc', 'simhei.ttf', 'simsun.ttc']
    for n in names:
        p = os.path.join('C:/Windows/Fonts', n)
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()

F12 = find_font(12, True)
F11 = find_font(11, True)
F10 = find_font(10, True)
F14 = find_font(14, True)

# ---------- 4. 状态栏底图 ----------
BAR_W, BAR_H = 240, 41
bar = Image.new('RGBA', (BAR_W, BAR_H), (0, 0, 0, 0))
bd = ImageDraw.Draw(bar)
# 晴空浅蓝玻璃底，让蓝色标题清晰可读
for y in range(BAR_H):
    t = y / (BAR_H - 1)
    c = mix(C_CLOUD, mix(C_LIGHT, C_CLOUD, 0.55), t)
    bd.line([(0, y), (BAR_W, y)], fill=tuple(int(x) for x in c) + (250,))
bd.line([(2, 1), (BAR_W - 3, 1)], fill=(255, 255, 255, 255))
bd.rectangle([0, 0, BAR_W - 1, BAR_H - 1], outline=tuple(int(x) for x in C_DEEP) + (255,))
# 左侧放抠出的完整 logo（保留「素晴」下方黑底与白色副标题「～不連続存在～」）
logo_h = 33
logo_w = int(round(logo_cut.width * logo_h / logo_cut.height))
logo_small = logo_cut.resize((logo_w, logo_h), Image.Resampling.LANCZOS)
bar.alpha_composite(logo_small, (4, (BAR_H - logo_h) // 2))
bar.save(os.path.join(OUT, 'bar.png'))
print('BAR:', BAR_W, BAR_H, 'logo:', logo_w, logo_h)

# ---------- 5. 按钮三态 ----------
def button_img(label, state, kind='text'):
    S = 21
    im = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if state == 1:
        bg = mix(C_DEEP, C_MID, 0.35)
        edge = mix(C_LIGHT, C_DEEP, 0.45)
        fg = C_WHITE
    elif state == 2:
        bg = mix(C_MID, C_LIGHT, 0.45)
        edge = C_WHITE
        fg = C_WHITE
    else:
        bg = mix(C_DEEP, C_DARK, 0.45)
        edge = C_FIRST
        fg = C_FIRST
    bgc = tuple(int(x) for x in bg) + (255,)
    edgec = tuple(int(x) for x in edge) + (255,)
    fgc = tuple(int(x) for x in fg) + (255,)
    d.rounded_rectangle([1, 1, S - 2, S - 2], radius=4, fill=bgc, outline=edgec, width=1)
    if kind == 'text':
        font = F11 if len(label) <= 1 else (F10 if len(label) <= 2 else F10)
        bb = d.textbbox((0, 0), label, font=font)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        d.text(((S - tw) / 2 - bb[0], (S - th) / 2 - bb[1]), label, font=font, fill=fgc)
    elif kind == 'menu':
        for i, yy in enumerate([6, 10, 14]):
            d.line([(5, yy), (16 - i * 2, yy)], fill=fgc, width=2)
    elif kind == 'keyboard':
        d.rectangle([4, 6, 17, 15], outline=fgc, width=1)
        for yy in [9, 12]:
            for xx in [6, 9, 12, 15]:
                d.point((xx, yy), fill=fgc)
        d.line([(8, 15), (13, 15)], fill=fgc, width=1)
    elif kind == 'person':
        d.ellipse([7, 4, 13, 10], outline=fgc, width=1)
        d.arc([4, 10, 16, 20], 180, 360, fill=fgc, width=1)
    elif kind == 'person_on':
        d.ellipse([7, 4, 13, 10], fill=fgc)
        d.pieslice([4, 10, 16, 20], 180, 360, fill=fgc)
    return im

buttons = {
    'cn': ('中', 'text'), 'en': ('EN', 'text'), 'a': ('A', 'text'),
    'cn_biaodian': ('，。', 'text'), 'en_biaodian': (',.', 'text'),
    'quan': ('全', 'text'), 'ban': ('半', 'text'),
    'key': ('', 'keyboard'), 'menu': ('', 'menu'),
    'pass': ('', 'person'), 'passon': ('', 'person_on'),
}
for name, (label, kind) in buttons.items():
    for state in (1, 2, 3):
        button_img(label, state, kind).save(os.path.join(OUT, '%s%d.png' % (name, state)))
print('BUTTONS:', len(buttons) * 3)

# ---------- 6. 不支持模式警示图 ----------
WARN_W, WARN_H = 240, 41
warn = Image.new('RGBA', (WARN_W, WARN_H), (0, 0, 0, 0))
wd = ImageDraw.Draw(warn)
for y in range(WARN_H):
    c = mix(C_CLOUD, mix(C_LIGHT, C_CLOUD, 0.55), y / (WARN_H - 1))
    wd.line([(0, y), (WARN_W, y)], fill=tuple(int(x) for x in c) + (250,))
wd.rectangle([0, 0, WARN_W - 1, WARN_H - 1], outline=tuple(int(x) for x in C_DEEP) + (255,))
wl = logo_cut.resize((int(logo_cut.width * 24 / logo_cut.height), 24), Image.Resampling.LANCZOS)
warn.alpha_composite(wl, (6, 8))
wd.text((wl.width + 14, 14), '本皮肤仅支持横排模式', font=F12, fill=tuple(int(x) for x in C_DEEP) + (255,))
warn.save(os.path.join(OUT, 'warning.png'))
print('WARNING:', WARN_W, WARN_H)
