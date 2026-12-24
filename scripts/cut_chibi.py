# -*- coding: utf-8 -*-
"""从黑底立绘中抠出角色：删掉所有大面积纯黑背景块，保留角色内部的眼睛/发丝/阴影"""
import os
import cv2
import numpy as np
from PIL import Image

BASE = r'E:/搜狗皮肤/SogouImeSkinEditor/素晴日皮肤'
src = cv2.imdecode(np.fromfile(os.path.join(BASE, 'source', 'chibi_raw.jpg'), dtype=np.uint8), cv2.IMREAD_COLOR)
a = src[:, :, ::-1].astype(np.float32)  # RGB
h, w = a.shape[:2]
mx = a.max(axis=2)
mn = a.min(axis=2)

# 纯黑/近黑背景（原图背景为 (0,0,0)，角色深色线条多为暗棕或小块）
black = ((mx <= 22) & ((mx - mn) < 16)).astype(np.uint8)
n, lab, stats, _ = cv2.connectedComponentsWithStats(black, 8)
bg = np.zeros((h, w), np.uint8)
big = []
for i in range(1, n):
    area = stats[i, cv2.CC_STAT_AREA]
    if area > 5000:
        bg[lab == i] = 255
        big.append(int(area))
print('removed black regions:', big)

# 边缘 JPEG 黑晕：仅清理紧贴透明区的极暗像素
near = cv2.dilate(bg, np.ones((3, 3), np.uint8)) > 0
bg[near & (mx < 42)] = 255

alpha = 255 - bg
alpha = cv2.GaussianBlur(alpha, (3, 3), 0.45)

# 把边缘半透明处的残余暗色提亮，避免白底上出现黑边
edge = (alpha > 0) & (alpha < 250) & (mx < 90)
a[edge] = np.maximum(a[edge], 90)

out = np.zeros((h, w, 4), dtype=np.uint8)
out[:, :, :3] = np.clip(a, 0, 255).astype(np.uint8)
out[:, :, 3] = alpha
cut = Image.fromarray(out, 'RGBA')
bbox = cut.getbbox()
cut = cut.crop(bbox)
p = os.path.join(BASE, 'output', 'chibi_cut.png')
cut.save(p)

wht = Image.new('RGBA', cut.size, (255, 255, 255, 255))
wht.alpha_composite(cut)
wht.convert('RGB').save(os.path.join(BASE, 'output', 'chibi_on_white.png'))
print('CHIBI CUT:', cut.size, 'bbox', bbox,
      'transparent%', round((alpha == 0).mean() * 100, 1))
