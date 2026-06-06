#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
publish_to_wechat.py - 将文章内容自动发布到微信公众号草稿箱

用法：
    python publish_to_wechat.py \
        --appid wx51959e576090835d \
        --secret YOUR_SECRET \
        --title "文章标题" \
        --digest "摘要（可选）" \
        --content article_content.html \
        --cover cover.png \
        --banner banner.png

说明：
    - cover.png 作为公众号缩略图（永久素材），必须提供
    - banner.png 作为文章内头图，上传后会自动替换 content 中的 {{BANNER_URL}} 占位符
    - 成功后输出 draft media_id
    - IP 白名单：脚本内置了已信任的 IP 列表（TRUSTED_IPS），在 skill 层获取当前 IP 后比对
      如果 IP 在白名单内，skill 会直接跳过确认步骤
      如需添加新的信任 IP，请修改本文件顶部的 TRUSTED_IPS 集合
"""
import urllib.request
import json
import os
import sys
import argparse

# 已信任的 IP 白名单（用户已添加到微信白名单，无需提示确认）
TRUSTED_IPS = {
    "8.136.19.44",
    "42.98.221.66",
    "117.151.101.10",
    "211.72.235.82",
    "218.102.255.65",
    "219.79.18.202",
    "117.151.100.156",
    "203.198.11.1",
    "203.198.11.74",   # 2026-03-27 新增
    "117.151.101.45",   # 2026-06-06 新增
}


def get_access_token(appid, secret):
    url = ("https://api.weixin.qq.com/cgi-bin/token"
           "?grant_type=client_credential&appid=%s&secret=%s" % (appid, secret))
    with urllib.request.urlopen(url, timeout=15) as resp:
        data = json.loads(resp.read().decode())
    if "access_token" not in data:
        errcode = data.get("errcode", 0)
        errmsg = data.get("errmsg", "")
        if errcode == 40164:
            print("[error] IP不在白名单: %s" % errmsg)
            print("请将当前出口IP添加到微信白名单：")
            print("  登录 mp.weixin.qq.com → 设置与开发 → 基本配置 → IP白名单 → 修改")
            # 提示用户可修改 TRUSTED_IPS 来跳过检查
            print("如需添加到自动信任列表，请修改 publish_to_wechat.py 中的 TRUSTED_IPS")
        else:
            print("[error] Failed to get access_token: %s" % data)
        sys.exit(1)
    print("[ok] access_token acquired (expires %ss)" % data.get("expires_in", 7200))
    return data["access_token"]


def _multipart_upload(url, filepath, fieldname="media"):
    """通用 multipart/form-data 上传"""
    boundary = "----WXSkillBoundaryXYZ789"
    fname = os.path.basename(filepath)
    with open(filepath, "rb") as f:
        file_data = f.read()
    body = (
        "--%s\r\nContent-Disposition: form-data; name=\"%s\"; filename=\"%s\"\r\n"
        "Content-Type: image/png\r\n\r\n" % (boundary, fieldname, fname)
    ).encode("utf-8") + file_data + ("\r\n--%s--\r\n" % boundary).encode("utf-8")
    req = urllib.request.Request(url, data=body)
    req.add_header("Content-Type", "multipart/form-data; boundary=%s" % boundary)
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.loads(resp.read().decode())


def upload_cover(token, cover_path):
    """上传封面为永久素材，返回 media_id"""
    url = ("https://api.weixin.qq.com/cgi-bin/material/add_material"
           "?access_token=%s&type=thumb" % token)
    result = _multipart_upload(url, cover_path)
    if "media_id" not in result:
        print("[error] Cover upload failed: %s" % result)
        sys.exit(1)
    print("[ok] cover uploaded, media_id: %s" % result["media_id"])
    return result["media_id"]


def upload_banner(token, banner_path):
    """上传文章内图片，返回微信 CDN URL（长期有效）"""
    url = ("https://api.weixin.qq.com/cgi-bin/media/uploadimg"
           "?access_token=%s" % token)
    result = _multipart_upload(url, banner_path)
    if "url" not in result:
        print("[warn] Banner upload failed: %s — article will have no header image" % result)
        return None
    print("[ok] banner uploaded: %s" % result["url"])
    return result["url"]


def add_draft(token, title, digest, content, thumb_media_id):
    """推送文章到草稿箱，返回 media_id"""
    url = "https://api.weixin.qq.com/cgi-bin/draft/add?access_token=%s" % token
    payload = {
        "articles": [{
            "title": title,
            "author": "",
            "digest": digest,
            "content": content,
            "thumb_media_id": thumb_media_id,
            "need_open_comment": 1,
            "only_fans_can_comment": 0,
        }]
    }
    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(url, data=body,
                                  headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.loads(resp.read().decode())
    if data.get("errcode", 0) != 0 and "media_id" not in data:
        print("[error] Draft failed: %s" % data)
        sys.exit(1)
    media_id = data.get("media_id", "")
    print("[ok] draft pushed: %s" % media_id)
    return media_id


def check_ip_whitelist(appid, secret):
    """尝试获取 token 来检测 IP 是否在白名单内（副作用：顺便拿 token）"""
    return get_access_token(appid, secret)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="发布文章到微信公众号草稿箱")
    parser.add_argument("--appid", required=True)
    parser.add_argument("--secret", required=True)
    parser.add_argument("--title", required=True, help="文章标题")
    parser.add_argument("--digest", default="", help="文章摘要")
    parser.add_argument("--content", required=True, help="HTML 内容文件路径，或直接传 HTML 字符串")
    parser.add_argument("--cover", required=True, help="封面图路径（PNG）")
    parser.add_argument("--banner", default="", help="文章头图路径（PNG，可选）")
    parser.add_argument("--skip-ip-check", action="store_true", help="跳过IP检查（仅用于已确认IP在白名单内）")
    args = parser.parse_args()

    # 读取内容
    if os.path.exists(args.content):
        with open(args.content, "r", encoding="utf-8") as f:
            html_content = f.read()
    else:
        html_content = args.content  # 直接当 HTML 字符串

    # 执行发布流程
    print("=" * 55)
    print("  WeChat Book Article Publisher")
    print("  AppID: %s" % args.appid)
    print("=" * 55)

    token = get_access_token(args.appid, args.secret)

    # 上传封面
    thumb_id = upload_cover(token, args.cover)

    # 上传头图（可选）
    if args.banner and os.path.exists(args.banner):
        banner_url = upload_banner(token, args.banner)
        if banner_url:
            html_content = html_content.replace("{{BANNER_URL}}", banner_url)
    else:
        html_content = html_content.replace(
            '<img src="{{BANNER_URL}}"', '<!-- banner removed --><img src=""'
        )

    # 推送草稿
    draft_id = add_draft(token, args.title, args.digest, html_content, thumb_id)

    print()
    print("=" * 55)
    print("  SUCCESS! Article is in your draft box.")
    print("  Go to mp.weixin.qq.com -> Content -> Drafts")
    print("  Preview and click [Publish] to go live!")
    print("=" * 55)
    # 输出供其他脚本捕获
    print("DRAFT_MEDIA_ID=%s" % draft_id)
