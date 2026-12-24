# -*- coding: utf-8 -*-
"""生成四种模式的候选窗底图与 mask"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

BASE = r'E:/搜狗皮肤/SogouImeSkinEditor/素晴日皮肤'
SRC = os.path.join(BASE, 'source')
OUT = os.path.join(BASE, 'output')

main = Image.open(os.path.join(SRC, 'main_visual_raw.jpg')).convert('RGB')
char = Image.open(os.path.join(SRC, 'character_raw.jpg')).convert('RGB')
vert = Image.open(os.path.join(SRC, 'vertical_bg_raw.jpg')).convert('RGB')
logo = Image.open(os.path.join(OUT, 'logo_cut.png')).convert('RGBA')
sky_ref = Image.open(os.path.join(SRC, 'sky_ref_raw.jpg')).convert('RGB')
chibi = Image.open(os.path.join(OUT, 'chibi_cut.png')).convert('RGBA')

DEEP = np.array([12, 62, 128], dtype=float)
MID = np.array([22, 112, 190], dtype=float)
CLOUD = np.array([240, 250, 255], dtype=float)

def crop_scale(im, box, size, flip=False):
    c = im.crop(box)
    if flip:
        c = c.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    return c.resize(size, Image.Resampling.LANCZOS).convert('RGBA')

def overlay(im, color, alpha_map):
    """按 alpha_map(0..1, HxW) 叠加 color"""
    a = np.array(im).astype(float)
    h, w = a.shape[:2]
    am = np.broadcast_to(np.asarray(alpha_map, dtype=float), (h, w))
    col = np.array(color, dtype=float)
    a[:, :, :3] = a[:, :, :3] * (1 - am[:, :, None]) + col[None, None, :] * am[:, :, None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA')

def gradient_mask(w, h, direction='left', strength=0.55, fade_end=0.78):
    t = np.linspace(0, 1, w)
    if direction == 'left':
        m = np.clip(1 - t / fade_end, 0, 1) * strength
    elif direction == 'right':
        m = np.clip((t - (1 - fade_end)) / fade_end, 0, 1) * strength
    else:
        m = np.full(w, strength)
    return np.tile(m, (h, 1))

def finish(im, radius=8, tag=''):
    w, h = im.size
    # 圆角 + 细边框
    alpha = Image.new('L', (w, h), 0)
    d = ImageDraw.Draw(alpha)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=radius, fill=255)
    a = np.array(im)
    a[:, :, 3] = np.minimum(a[:, :, 3], np.array(alpha))
    out = Image.fromarray(a, 'RGBA')
    if radius > 0:
        dd = ImageDraw.Draw(out)
        dd.rounded_rectangle([0, 0, w - 1, h - 1], radius=radius,
                             outline=tuple(int(x) for x in CLOUD) + (220,), width=1)
    # 写出图片与对应 mask（mask 必须跟随实际 alpha，透明区才可穿透）
    out.save(os.path.join(OUT, tag + '.png'))
    mask = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    mask.putalpha(Image.fromarray(a[:, :, 3], 'L'))
    mask.save(os.path.join(OUT, tag + '_mask.png'))
    print(tag, out.size)

# ---------- Scheme_H1: 上方角色立绘 + 下方纯白输入条 + 右上角标题 logo ----------
# 画布加高：0..65 为透明挂件区（角色从输入栏上方探出），65..132 为 67px 输入条
H1_W, H1_H, BAR_TOP = 298, 132, 65
h1 = Image.new('RGBA', (H1_W, H1_H), (0, 0, 0, 0))
# 立绘先画在透明区，白条随后盖住下半身，角色头部完整露在输入栏上方
cw = 104
ch = int(round(chibi.height * cw / chibi.width))
chibi_part = chibi.resize((cw, ch), Image.Resampling.LANCZOS)

# 角色下缘 10px 羽化淡出 + 白色柔光，让立绘像「浮」在输入栏上方
fade_top = max(0, BAR_TOP - 10)
ca = np.array(chibi_part).astype(float)
fade = np.ones(ch, dtype=float)
for y in range(fade_top, min(BAR_TOP, ch)):
    fade[y] = (BAR_TOP - y) / float(BAR_TOP - fade_top)
ca[:, :, 3] *= fade[:, None]
chibi_part = Image.fromarray(np.clip(ca, 0, 255).astype(np.uint8), 'RGBA')
glow_a = chibi_part.getchannel('A').filter(ImageFilter.GaussianBlur(3))
glow = Image.new('RGBA', chibi_part.size, (255, 255, 255, 0))
glow.putalpha(glow_a.point(lambda v: int(v * 0.35)))
h1.alpha_composite(glow, (194, 0))
h1.alpha_composite(chibi_part, (194, 0))

# 晴空输入条：取参考图右侧偏下的「蓝天＋流云」区（C_right），提亮为高调晴空蓝白，保证深色候选字可读
sky_bar = sky_ref.crop((650, 180, 1280, 520)).resize((H1_W, H1_H - BAR_TOP),
                                                     Image.Resampling.LANCZOS).convert('RGBA')
sky_bar = overlay(sky_bar, CLOUD, 0.52)
t_bar = np.linspace(0, 1, H1_H - BAR_TOP)[:, None] ** 1.3
sky_bar = overlay(sky_bar, [255, 255, 255], np.tile(t_bar * 0.48, (1, H1_W)))
# 中间横向拉伸区 x=159..185 内的云朵高亮会被拉成白带：
# 用左侧晴空蓝的逐行颜色覆盖该区并左右羽化，拉宽时与背景蓝无缝衔接
sb = np.array(sky_bar).astype(float)
ref_blue = np.median(sb[:, 100:150, :3], axis=1)  # (H,3) 每行背景蓝基准
x0, x1, feather = 159, 185, 12
for x in range(x0 - feather, x1 + feather + 1):
    if x < x0:
        a = (x - (x0 - feather)) / float(feather)
    elif x > x1:
        a = ((x1 + feather) - x) / float(feather)
    else:
        a = 1.0
    sb[:, x, :3] = sb[:, x, :3] * (1 - a) + ref_blue * a
sky_bar = Image.fromarray(np.clip(sb, 0, 255).astype(np.uint8), 'RGBA')
h1.paste(sky_bar, (0, BAR_TOP), sky_bar)
d = ImageDraw.Draw(h1)
SEP = (197, 216, 234, 255)
d.line([(0, H1_H - 1), (H1_W - 1, H1_H - 1)], fill=SEP)
d.line([(0, BAR_TOP), (0, H1_H - 1)], fill=SEP)
d.line([(H1_W - 1, BAR_TOP), (H1_W - 1, H1_H - 1)], fill=SEP)
d.line([(0, BAR_TOP), (190, BAR_TOP)], fill=SEP)
# 左侧文字区起点点缀：2px 细竖线 + 顶端小圆点，完全落在左 8px 留白内
d.line([(4, BAR_TOP + 16), (4, H1_H - 16)], fill=(87, 139, 189, 255), width=2)
d.ellipse([3, BAR_TOP + 12, 6, BAR_TOP + 15], fill=(20, 82, 145, 255))

# 右上角完整标题 logo（保留「素晴」下方黑底与白色副标题「～不連続存在～」，位于右侧固定区内）
title_w = 105
title_h = int(round(logo.height * title_w / logo.width))
logo_small = logo.resize((title_w, title_h), Image.Resampling.LANCZOS)
h1.alpha_composite(logo_small, (H1_W - title_w - 6,
                                BAR_TOP + (H1_H - BAR_TOP - title_h) // 2))
finish(h1, 0, 'skin1')

# ---------- Scheme_H2: 横排拼音行 / 候选行（浅白底，适配深色文字） ----------
h2p = Image.new('RGBA', (298, 50), (255, 255, 255, 255))
h2p = overlay(h2p, CLOUD, gradient_mask(298, 50, 'right', 0.35, 0.6))
finish(h2p, 0, 'skin1_1')

h2c = Image.new('RGBA', (298, 50), (255, 255, 255, 255))
h2c = overlay(h2c, CLOUD, gradient_mask(298, 50, 'right', 0.35, 0.6))
finish(h2c, 0, 'skin1_2')

# ---------- Scheme_V1: 竖排主窗 240x182（浅蓝白覆层，主视觉由岐蓝天图，无小 logo） ----------
v1 = crop_scale(main, (8, 0, 1272, 960), (240, 182))
v1 = overlay(v1, CLOUD, 0.55)
v1 = overlay(v1, np.array([214, 232, 248], dtype=float),
             gradient_mask(240, 182, 'left', 0.18, 0.75))
finish(v1, 8, 'skin2')

# ---------- Scheme_V2: 竖排拼音行 / 候选行（浅蓝白覆层，适配深色文字） ----------
v2p = crop_scale(char, (0, 40, 1280, 255), (298, 50))
v2p = overlay(v2p, CLOUD, 0.60)
finish(v2p, 7, 'skin2_1')

v2c = crop_scale(char, (0, 380, 1280, 1058), (298, 158))
v2c = overlay(v2c, CLOUD, 0.58)
finish(v2c, 8, 'skin2_2')

# ---------- 单独保存用户指定的 character.png ----------
char.resize((640, 906), Image.Resampling.LANCZOS).save(os.path.join(OUT, 'character.png'))
