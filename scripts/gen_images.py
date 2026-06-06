#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
gen_images.py - 生成公众号封面图和文章内头图
用法：
    python gen_images.py --title "书名" --author "作者" --publisher "出版社" --date "2026.01"
                          --cover output/cover.png --banner output/banner.png
"""
import os
import sys
import math
import argparse


def parse_theme(theme_str):
    """
    解析主题配置字符串，返回颜色配置字典。
    格式: "bg1_r,bg1_g,bg1_b:bg2_r,bg2_g,bg2_b:accent_r,accent_g,accent_b"
    预设主题: dark_red / dark_blue / dark_purple / gold / green
    """
    presets = {
        # ── 5种书籍类型主题（与 SKILL.md A/B/C/D/E 模板对应）──
        # A型：商业/经济/投资 → 深蓝+橙色
        "type_a":      ((5, 15, 35),   (10, 30, 60),   (249, 115, 22)),
        # B型：历史/传记/政治 → 深棕+金色
        "type_b":      ((28, 10, 0),   (50, 25, 5),    (212, 160, 23)),
        # C型：科技/未来/社会 → 暗黑+青绿
        "type_c":      ((10, 15, 20),  (15, 25, 35),   (6, 182, 212)),
        # D型：哲学/心理/认知 → 深紫+浅金（原默认风格）
        "type_d":      ((20, 5, 45),   (45, 13, 107),  (139, 92, 246)),
        # E型：社会/人文/生死 → 深绿+米白
        "type_e":      ((10, 40, 20),  (15, 65, 30),   (52, 211, 153)),

        # ── 兼容旧名称，保留以防脚本引用 ──
        "dark_red":    ((15, 5, 5),    (40, 10, 10),   (233, 69, 96)),
        "dark_blue":   ((5, 10, 30),   (10, 25, 60),   (56, 189, 248)),
        "dark_purple": ((20, 5, 45),   (45, 13, 107),  (139, 92, 246)),
        "gold":        ((20, 15, 5),   (45, 35, 10),   (212, 175, 55)),
        "green":       ((5, 20, 10),   (10, 45, 20),   (52, 211, 153)),
    }
    if theme_str in presets:
        return presets[theme_str]
    # 自定义格式解析
    try:
        parts = theme_str.split(":")
        bg1 = tuple(int(x) for x in parts[0].split(","))
        bg2 = tuple(int(x) for x in parts[1].split(","))
        accent = tuple(int(x) for x in parts[2].split(","))
        return bg1, bg2, accent
    except Exception:
        return presets["dark_purple"]


def generate_cover(path, title, author, publisher, date, theme="dark_purple"):
    """生成封面图 900x383，微信公众号缩略图标准尺寸"""
    from PIL import Image, ImageDraw, ImageFont

    bg1, bg2, accent = parse_theme(theme)
    ar, ag, ab = accent

    W, H = 900, 383
    img = Image.new("RGB", (W, H))
    draw = ImageDraw.Draw(img)

    # 渐变背景
    for y in range(H):
        t = y / H
        r = int(bg1[0] + (bg2[0] - bg1[0]) * t)
        g = int(bg1[1] + (bg2[1] - bg1[1]) * t)
        b = int(bg1[2] + (bg2[2] - bg1[2]) * t)
        draw.line([(0, y), (W, y)], fill=(r, g, b))

    # 光晕叠加（用主题色）
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    for i in range(160, 0, -2):
        alpha = max(0, int(6 * i / 160))
        d.ellipse([-60 + 160 - i, -60 + 160 - i, -60 + 160 + i, -60 + 160 + i],
                  fill=(ar, ag // 2, ab // 2, alpha))
    for i in range(120, 0, -2):
        alpha = max(0, int(4 * i / 120))
        d.ellipse([W - 40 - i, H - 40 - i, W - 40 + i, H - 40 + i],
                  fill=(ar, ag, ab // 3, alpha))
    img = Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")
    draw = ImageDraw.Draw(img)

    # 字体加载（自动 fallback）
    font_paths = [
        "C:/Windows/Fonts/msyh.ttc",
        "C:/Windows/Fonts/simhei.ttf",
        "C:/Windows/Fonts/simsun.ttc",
        "/System/Library/Fonts/PingFang.ttc",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    ]
    font_large = font_medium = font_small = None
    for fp in font_paths:
        if os.path.exists(fp):
            try:
                from PIL import ImageFont
                font_large = ImageFont.truetype(fp, 40)
                font_medium = ImageFont.truetype(fp, 22)
                font_small = ImageFont.truetype(fp, 15)
                break
            except Exception:
                continue
    if font_large is None:
        from PIL import ImageFont
        font_large = font_medium = font_small = ImageFont.load_default()

    # 标签（用主题色）
    tag_fill = (min(ar, 120), min(ag, 20), min(ab, 40))
    tag_outline = (min(ar + 80, 255), min(ag + 60, 200), min(ab + 80, 200))
    draw.rounded_rectangle([60, 50, 155, 80], radius=14, fill=tag_fill)
    draw.rounded_rectangle([60, 50, 155, 80], radius=14, outline=tag_outline, width=1)
    draw.text((107, 65), "读书分享", fill=(min(ar + 120, 255), min(ag + 100, 220), min(ab + 100, 220)),
              font=font_small, anchor="mm")

    # 书名（支持长书名自动截断）
    display_title = title if len(title) <= 12 else title[:12] + "…"
    draw.text((60, 105), display_title, fill=(255, 255, 255), font=font_large)

    # 作者
    draw.text((60, 162), author, fill=(min(ar + 100, 255), min(ag + 80, 200), min(ab + 80, 200)),
              font=font_medium)

    # 分割线
    draw.line([(60, 200), (340, 200)], fill=(ar, ag, ab), width=2)

    # 出版信息
    pub_info = "%s  %s" % (publisher, date)
    draw.text((60, 215), pub_info, fill=(min(ar + 50, 180), min(ag + 40, 150), min(ab + 40, 160)),
              font=font_small)

    # 右侧装饰圆环
    for radius, opacity in [(105, 40), (90, 60), (75, 80)]:
        overlay2 = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d2 = ImageDraw.Draw(overlay2)
        cx, cy = 730, 190
        d2.ellipse([cx - radius, cy - radius, cx + radius, cy + radius],
                   outline=(ar, ag // 2, ab // 2, opacity), width=1)
        img = Image.alpha_composite(img.convert("RGBA"), overlay2).convert("RGB")
        draw = ImageDraw.Draw(img)

    # 右侧点阵装饰
    for i in range(18):
        angle = i * (2 * math.pi / 18)
        cx, cy, r = 730, 190, 95
        x = cx + r * math.cos(angle)
        y = cy + r * math.sin(angle)
        intensity = int(160 + 95 * abs(math.sin(angle * 3)))
        dot_r = min(int(ar * intensity / 200), 255)
        dot_g = min(int(ag * intensity / 200), 100)
        dot_b = min(int(ab * intensity / 200), 120)
        draw.ellipse([x - 3, y - 3, x + 3, y + 3], fill=(dot_r, dot_g, dot_b))

    # 底部水印
    draw.text((60, H - 33), "每周一本好书 | 读书博主推荐",
              fill=(min(ar // 2, 120), min(ag // 2, 80), min(ab // 2, 80)), font=font_small)

    img.save(path, "PNG", quality=95)
    print("[ok] cover -> %s" % path)


def generate_banner(path, title, author, publisher, date, theme="dark_purple"):
    """生成文章内头图 900x400"""
    from PIL import Image, ImageDraw, ImageFont

    bg1, bg2, accent = parse_theme(theme)
    ar, ag, ab = accent

    W, H = 900, 400
    img = Image.new("RGB", (W, H))
    draw = ImageDraw.Draw(img)

    # 渐变
    for y in range(H):
        t = y / H
        r = int(bg1[0] + (bg2[0] - bg1[0]) * t)
        g = int(bg1[1] + (bg2[1] - bg1[1]) * t)
        b = int(bg1[2] + (bg2[2] - bg1[2]) * t)
        draw.line([(0, y), (W, y)], fill=(r, g, b))

    # 中心光晕
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    for i in range(180, 0, -2):
        alpha = max(0, int(8 * i / 180))
        d.ellipse([W // 2 - i, H // 2 - i, W // 2 + i, H // 2 + i],
                  fill=(ar // 2, ag // 4, ab // 4, alpha))
    img = Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")
    draw = ImageDraw.Draw(img)

    # 字体
    font_paths = [
        "C:/Windows/Fonts/msyh.ttc",
        "C:/Windows/Fonts/simhei.ttf",
        "C:/Windows/Fonts/simsun.ttc",
    ]
    font_title = font_sub = font_tag = None
    for fp in font_paths:
        if os.path.exists(fp):
            try:
                from PIL import ImageFont
                font_title = ImageFont.truetype(fp, 50)
                font_sub = ImageFont.truetype(fp, 20)
                font_tag = ImageFont.truetype(fp, 14)
                break
            except Exception:
                continue
    if font_title is None:
        from PIL import ImageFont
        font_title = font_sub = font_tag = ImageFont.load_default()

    # 网状装饰
    nodes = []
    for i in range(12):
        angle = i * (2 * math.pi / 12)
        r = 145
        nodes.append((W // 2 + r * math.cos(angle), H // 2 + r * math.sin(angle)))

    overlay2 = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d2 = ImageDraw.Draw(overlay2)
    for i in range(len(nodes)):
        for j in range(i + 2, len(nodes), 3):
            d2.line([nodes[i], nodes[j]], fill=(ar // 3, ag // 4, ab // 4, 120), width=1)
    for nx, ny in nodes:
        d2.ellipse([nx - 4, ny - 4, nx + 4, ny + 4],
                   fill=(min(ar + 50, 255), min(ag + 30, 150), min(ab + 30, 150), 200))
    d2.ellipse([W // 2 - 22, H // 2 - 22, W // 2 + 22, H // 2 + 22],
               fill=(ar // 2, ag // 4, ab // 4, 255))
    d2.ellipse([W // 2 - 13, H // 2 - 13, W // 2 + 13, H // 2 + 13],
               fill=(ar, ag // 2, ab // 2, 255))
    img = Image.alpha_composite(img.convert("RGBA"), overlay2).convert("RGB")
    draw = ImageDraw.Draw(img)

    # 文字
    draw.text((W // 2, 50), "读书分享 · 深度解析",
              fill=(min(ar + 80, 220), min(ag + 60, 160), min(ab + 60, 160)), font=font_tag, anchor="mm")

    display_title = title if len(title) <= 12 else title[:12] + "…"
    draw.text((W // 2, 140), display_title, fill=(255, 255, 255), font=font_title, anchor="mm")

    draw.text((W // 2, 210), author,
              fill=(min(ar + 100, 240), min(ag + 80, 180), min(ab + 80, 180)), font=font_sub, anchor="mm")

    draw.line([(W // 2 - 120, 250), (W // 2 + 120, 250)], fill=(ar, ag // 2, ab // 2), width=1)

    pub_info = "%s · %s" % (publisher, date)
    draw.text((W // 2, 272), pub_info,
              fill=(min(ar + 40, 160), min(ag + 30, 120), min(ab + 30, 130)), font=font_tag, anchor="mm")

    # 底部装饰点
    for i in range(7):
        x = W // 2 - 60 + i * 20
        brightness = 255 if i == 3 else (200 if abs(i - 3) == 1 else (140 if abs(i - 3) == 2 else 70))
        dot_r = min(int(ar * brightness / 200), 255)
        dot_g = min(int(ag * brightness / 255), 80)
        dot_b = min(int(ab * brightness / 255), 100)
        draw.ellipse([x - 4, H - 48 - 4, x + 4, H - 48 + 4], fill=(dot_r, dot_g, dot_b))

    img.save(path, "PNG", quality=95)
    print("[ok] banner -> %s" % path)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="生成公众号图片素材")
    parser.add_argument("--title", required=True, help="书名")
    parser.add_argument("--author", required=True, help="作者（含译者）")
    parser.add_argument("--publisher", default="", help="出版社")
    parser.add_argument("--date", default="", help="出版日期，如 2026.01")
    parser.add_argument("--cover", default="cover.png", help="封面图输出路径")
    parser.add_argument("--banner", default="banner.png", help="头图输出路径")
    parser.add_argument("--theme", default="type_d",
                        help="主题: type_a(商业/经济) type_b(历史/传记) type_c(科技/未来) "
                             "type_d(哲学/心理,默认) type_e(社会/人文) "
                             "或自定义 r,g,b:r,g,b:r,g,b")
    args = parser.parse_args()

    try:
        generate_cover(args.cover, args.title, args.author, args.publisher, args.date, args.theme)
        generate_banner(args.banner, args.title, args.author, args.publisher, args.date, args.theme)
    except ImportError:
        print("[error] Pillow not installed. Run: pip install Pillow")
        sys.exit(1)
