# -*- coding: utf-8 -*-
"""生成 skin.ini 并打包 .ssf，同时生成效果预览页"""
import os
import re
import zipfile
from PIL import Image

BASE = r'E:/搜狗皮肤/SogouImeSkinEditor/素晴日皮肤'
OUT = os.path.join(BASE, 'output')
SSF = r'E:/搜狗皮肤/SogouImeSkinEditor/素晴日～不連続存在～.ssf'

pal = {}
with open(os.path.join(OUT, 'palette.txt'), encoding='utf-8') as f:
    for line in f:
        m = re.search(r'(\w+)\s+(\w+)\s+#[0-9A-Fa-f]{6}\s+\((0x[0-9a-f]{6})\)', line)
        if m:
            pal[m.group(2)] = m.group(3)
print('colors:', pal)

ini = """[General]
skin_name=素晴日～不連続存在～
skin_version=1.0
skin_author=WorkBuddy
skin_email=
skin_time=2026-12-24
skin_info=素晴らしき日々 ～不連続存在～ / 美好的一天

[Display]
font_size=16
font_ch=微软雅黑
font_en=Arial
pinyin_color={pinyin_color}
zhongwen_first_color={first_color}
zhongwen_color={zhongwen_color}
comphint_color={comphint_color}
use_gdip=1
aero=1
glow=0

[Scheme_H1]
pic=skin1.png
pic_mask=skin1_mask.png
layout_horizontal=0,159,113
layout_vertical=0,65,6
pinyin_marge=72,2,10,112
zhongwen_marge=8,8,10,112

[Scheme_H2]
pinyin_pic=skin1_1.png
pinyin_pic_mask=skin1_1_mask.png
pinyin_layout_horizontal=0,186,88
pinyin_layout_vertical=2,6,6
pinyin_marge=16,3,25,50
zhongwen_pic=skin1_2.png
zhongwen_pic_mask=skin1_2_mask.png
zhongwen_layout_horizontal=0,185,89
zhongwen_layout_vertical=2,6,2
zhongwen_marge=15,3,25,50

[Scheme_V1]
pic=skin2.png
pic_mask=skin2_mask.png
layout_horizontal=0,128,100
layout_vertical=0,94,40
pinyin_marge=9,4,25,50
zhongwen_marge=12,5,25,50

[Scheme_V2]
pinyin_pic=skin2_1.png
pinyin_pic_mask=skin2_1_mask.png
pinyin_layout_horizontal=0,196,65
pinyin_layout_vertical=2,6,6
pinyin_marge=14,3,25,50
zhongwen_pic=skin2_2.png
zhongwen_pic_mask=skin2_2_mask.png
zhongwen_layout_horizontal=0,195,79
zhongwen_layout_vertical=0,75,34
zhongwen_marge=20,35,25,50

[StatusBar]
pic=bar.png
cn_en_display=1
cn_en_pos=104,10
cn_en=cn1.png,en1.png,a1.png
cn_en_down=cn3.png,en3.png,a3.png
cn_en_hover=cn2.png,en2.png,a2.png
biaodian_display=1
biaodian_pos=125,10
biaodian=cn_biaodian1.png,en_biaodian1.png
biaodian_down=cn_biaodian3.png,en_biaodian3.png
biaodian_hover=cn_biaodian2.png,en_biaodian2.png
quan_ban_display=1
quan_ban_pos=146,10
quan_ban=quan1.png,ban1.png
quan_ban_down=quan3.png,ban3.png
quan_ban_hover=quan2.png,ban2.png
softkeyboard_display=1
softkeyboard_pos=167,10
softkeyboard=key1.png
softkeyboard_down=key3.png
softkeyboard_hover=key2.png
menu_display=1
menu_pos=209,10
menu=menu1.png
menu_down=menu3.png
menu_hover=menu2.png
passport_display=1
passport_pos=188,10
passport=pass1.png,passon1.png
passport_down=pass3.png,passon3.png
passport_hover=pass2.png,passon2.png
""".format(
    pinyin_color=pal['pinyin_color'],
    first_color=pal['first_color'],
    zhongwen_color=pal['zhongwen_color'],
    comphint_color=pal['comphint_color'],
)

ini_path = os.path.join(OUT, 'skin.ini')
with open(ini_path, 'wb') as f:
    f.write(b'\xff\xfe' + ini.replace('\n', '\r\n').encode('utf-16le'))

# 打包所有文件（皮肤引用 + 备用警示图 + 素材留档）
files = sorted(os.listdir(OUT))
with zipfile.ZipFile(SSF, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    for name in files:
        p = os.path.join(OUT, name)
        if os.path.isfile(p):
            z.write(p, name)
print('SSF:', SSF, os.path.getsize(SSF), 'bytes,', len(files), 'files')

# 校验 ini 引用的图片全部存在
missing = set()
for line in ini.splitlines():
    m = re.match(r'^(pic|pic_mask|.*_pic|.*_pic_mask|cn_en|cn_en_down|cn_en_hover|biaodian|biaodian_down|biaodian_hover|quan_ban|quan_ban_down|quan_ban_hover|softkeyboard|softkeyboard_down|softkeyboard_hover|menu|menu_down|menu_hover|passport|passport_down|passport_hover)=(.*)$', line)
    if m:
        for fn in m.group(2).split(','):
            fn = fn.strip()
            if fn and not os.path.exists(os.path.join(OUT, fn)):
                missing.add(fn)
print('MISSING:', missing)

# ---------- 效果预览页 ----------
py = pal['pinyin_color']
first = pal['first_color']
normal = pal['zhongwen_color']
# BGR -> RGB
def to_rgb(v):
    v = int(v, 16)
    return '#%02X%02X%02X' % (v & 0xff, (v >> 8) & 0xff, (v >> 16) & 0xff)

html = """<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8"><title>素晴日 ～不連続存在～ 皮肤预览</title>
<style>
body{margin:0;background:#eef5fb;font-family:"Microsoft YaHei",sans-serif;color:#12345a;padding:28px}
h1{font-size:20px;margin:0 0 6px}p.sub{font-size:13px;color:#5a7b9c;margin:0 0 24px}
.card{background:#fff;border:1px solid #cfe0f0;border-radius:12px;padding:20px 24px;margin-bottom:18px;max-width:720px}
h2{font-size:14px;margin:0 0 12px;color:#145291}
.stage{background:linear-gradient(135deg,#f7fbff,#dceaf7);border:1px dashed #b7d0e6;border-radius:8px;padding:26px;display:flex;flex-direction:column;align-items:flex-start;gap:8px}
.win{position:relative;display:inline-block}
.win img{display:block}
.txt{position:absolute;left:14px;top:72px;color:%(py)s;font-size:12px}
.txt2{position:absolute;left:14px;top:96px;font-size:15px}
.f{color:%(first)s;font-weight:600}.n{color:%(normal)s;margin-left:12px}
.bar{position:relative;display:inline-block;margin-top:6px}
.bar .b{position:absolute;top:10px;width:21px;height:21px}
.b1{left:104px}.b2{left:125px}.b3{left:146px}.b4{left:167px}.b5{left:188px}.b6{left:209px}
.meta{font-size:12px;color:#5a7b9c;margin-top:10px}
</style></head><body>
<h1>素晴日 ～不連続存在～ · 搜狗输入法皮肤预览</h1>
<p class="sub">四种模式均已制作；下方为模拟打字效果，文字为输入法实时绘制。</p>
<div class="card"><h2>Scheme_H1 · 横排单行（主要模式）</h2>
<div class="stage"><div class="win"><img src="skin1.png" width="298" height="132">
<div class="txt">suqingri</div><div class="txt2"><span class="f">1.素晴日</span><span class="n">2.美好的一天</span></div></div>
<div class="bar"><img src="bar.png" width="240" height="41">
<img class="b b1" src="cn1.png"><img class="b b2" src="cn_biaodian1.png"><img class="b b3" src="quan1.png"><img class="b b4" src="key1.png"><img class="b b5" src="pass1.png"><img class="b b6" src="menu1.png"></div>
<div class="meta">状态栏 240×41：左侧为从标题图抠出的「素晴らしき日々 ～不連続存在～」，右侧为深蓝主题按钮（含三态）</div></div></div>
<div class="card"><h2>Scheme_V1 · 竖排主窗</h2>
<div class="stage"><div class="win"><img src="skin2.png" width="240" height="182"></div></div></div>
<div class="card"><h2>Scheme_H2 / V2 · 拼音行与候选行分离</h2>
<div class="stage">
<div class="win"><img src="skin1_1.png" width="298" height="50"></div>
<div class="win"><img src="skin1_2.png" width="298" height="50"></div>
<div class="win"><img src="skin2_1.png" width="298" height="50"></div>
<div class="win"><img src="skin2_2.png" width="298" height="158"></div>
</div></div>
</body></html>""" % {'py': to_rgb(py), 'first': to_rgb(first), 'normal': to_rgb(normal)}

with open(os.path.join(BASE, 'preview.html'), 'w', encoding='utf-8') as f:
    f.write(html)
print('PREVIEW:', os.path.join(BASE, 'preview.html'))
