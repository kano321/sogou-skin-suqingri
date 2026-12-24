# -*- coding: utf-8 -*-
"""生成搜狗皮肤商城投稿用精简 .ssf（<600KB）及效果图/列表缩略图"""
import os
import re
import zipfile
from PIL import Image, ImageDraw, ImageFont

BASE = r'E:/搜狗皮肤/SogouImeSkinEditor/素晴日皮肤'
OUT = os.path.join(BASE, 'output')
SSF_FULL = r'E:/搜狗皮肤/SogouImeSkinEditor/素晴日～不連続存在～.ssf'
SSF_LITE = os.path.join(BASE, '素晴日～不連続存在～_商城版.ssf')

# 1) 只打包 skin.ini 实际引用的图片
z = zipfile.ZipFile(SSF_FULL)
ini = z.read('skin.ini').decode('utf-16')
refs = set()
for line in ini.splitlines():
    m = re.match(r'^(pic|pic_mask|.*_pic|.*_pic_mask|cn_en|cn_en_down|cn_en_hover|biaodian|biaodian_down|biaodian_hover|quan_ban|quan_ban_down|quan_ban_hover|softkeyboard|softkeyboard_down|softkeyboard_hover|menu|menu_down|menu_hover|passport|passport_down|passport_hover)=(.*)$', line)
    if m:
        for fn in m.group(2).split(','):
            if fn.strip():
                refs.add(fn.strip())
with zipfile.ZipFile(SSF_LITE, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as out:
    out.writestr('skin.ini', ini.encode('utf-16'))
    for fn in sorted(refs):
        out.write(os.path.join(OUT, fn), fn)
print('LITE SSF:', SSF_LITE, os.path.getsize(SSF_LITE), 'bytes,', 1 + len(refs), 'files')

# 2) 商城效果图 500x350 JPG（<=600KB）
W, H = 500, 350
bg = Image.open(os.path.join(BASE, 'source', 'main_visual_raw.jpg')).convert('RGB')
bg = bg.resize((W, H), Image.Resampling.LANCZOS)
canvas = Image.blend(bg, Image.new('RGB', (W, H), (242, 249, 255)), 0.62)
d = ImageDraw.Draw(canvas)

f_title = ImageFont.truetype('C:/Windows/Fonts/msyhbd.ttc', 18)
f_sub = ImageFont.truetype('C:/Windows/Fonts/msyh.ttc', 11)
f_py = ImageFont.truetype('C:/Windows/Fonts/msyh.ttc', 11)
f_cn = ImageFont.truetype('C:/Windows/Fonts/msyhbd.ttc', 14)
d.text((22, 16), '素晴日 ～不連続存在～', font=f_title, fill=(20, 82, 145))
d.text((22, 40), '美好的一天 · 搜狗拼音输入法皮肤', font=f_sub, fill=(74, 110, 150))

skin1 = Image.open(os.path.join(OUT, 'skin1.png')).convert('RGBA')
bar = Image.open(os.path.join(OUT, 'bar.png')).convert('RGBA')
x, y = 40, 96
canvas.paste(skin1, (x, y), skin1)
d.text((x + 14, y + 72), 'suqingri', font=f_py, fill=(74, 110, 150))
d.text((x + 14, y + 96), '1.素晴日', font=f_cn, fill=(0, 93, 184))
d.text((x + 88, y + 96), '2.美好的一天', font=f_cn, fill=(27, 42, 58))
canvas.paste(bar, (x, y + 140), bar)
for name, bx in [('cn1', 104), ('cn_biaodian1', 125), ('quan1', 146),
                 ('key1', 167), ('pass1', 188), ('menu1', 209)]:
    im = Image.open(os.path.join(OUT, name + '.png')).convert('RGBA')
    canvas.paste(im, (x + bx, y + 150), im)

skin2 = Image.open(os.path.join(OUT, 'skin2.png')).convert('RGBA')
vx, vy = 228, 168
canvas.paste(skin2, (vx, vy), skin2)
d.text((vx + 10, vy + 10), 'd', font=f_py, fill=(74, 110, 150))
d.text((vx + 10, vy + 32), '1.的  2.得  3.地', font=f_cn, fill=(27, 42, 58))
d.text((228, 154), '竖排模式', font=f_sub, fill=(74, 110, 150))

d.text((22, 324), '支持横排单行 / 横排双行 / 竖排 / 竖排扩展四种输入模式', font=f_sub, fill=(74, 110, 150))
preview = os.path.join(BASE, '商城效果图.jpg')
canvas.save(preview, 'JPEG', quality=92)
print('PREVIEW JPG:', preview, canvas.size, os.path.getsize(preview), 'bytes')

# 3) 列表缩略图 420x210 JPG（<=600KB）
tb = Image.blend(bg.resize((420, 210), Image.Resampling.LANCZOS),
                 Image.new('RGB', (420, 210), (242, 249, 255)), 0.58)
td = ImageDraw.Draw(tb)
td.text((16, 12), '素晴日 ～不連続存在～', font=f_title, fill=(20, 82, 145))
tb.paste(skin1, (20, 62), skin1)
td.text((34, 134), 'suqingri', font=f_py, fill=(74, 110, 150))
td.text((34, 158), '1.素晴日', font=f_cn, fill=(0, 93, 184))
td.text((108, 158), '2.美好的一天', font=f_cn, fill=(27, 42, 58))
tb.paste(bar, (20, 166), bar)
for name, bx in [('cn1', 104), ('cn_biaodian1', 125), ('quan1', 146),
                 ('key1', 167), ('pass1', 188), ('menu1', 209)]:
    im = Image.open(os.path.join(OUT, name + '.png')).convert('RGBA')
    tb.paste(im, (20 + bx, 176), im)
s2 = skin2.resize((180, 137), Image.Resampling.LANCZOS)
tb.paste(s2, (222, 62), s2)
thumb_path = os.path.join(BASE, '商城列表缩略图.jpg')
tb.save(thumb_path, 'JPEG', quality=92)
print('THUMB JPG:', thumb_path, tb.size, os.path.getsize(thumb_path), 'bytes')
