---
name: ""
description: 公众号写作全流程技能：接收书名→三路搜索→10标题候选→按模板写HTML文章→humanizer润色→配图→生成封面→推草稿箱
metadata: 
  node_type: memory
  type: reference
  originSessionId: 1a4f0009-4fba-4744-9f0a-b6b73d8f9789
---

# 公众号写作 Skill 全流程

## 位置
`~/.workbuddy/skills/公众号写作/`

## 核心文件
- `SKILL.md` — 完整工作流定义（938行，极详细）
- `scripts/gen_images.py` — Pillow 生成封面(900×383) + 头图(900×400)
- `scripts/publish_to_wechat.py` — 微信 API：获取token→上传封面(永久素材)→上传头图(CDN URL)→替换占位符→推草稿箱
- `references/wechat_api.md` — AppID/AppSecret/API文档/错误码

## 执行流程（6步）

### Step 1：IP白名单检查
- 查 `https://api4.my-ip.io/ip` 获取当前出口IP
- 已信任IP列表：8.136.19.44, 42.98.221.66, 117.151.101.10, 211.72.235.82, 218.102.255.65, 219.79.18.202, 117.151.100.156, 203.198.11.1, 203.198.11.74, 119.237.242.229
- 在列表中则跳过，不在则提示用户去 mp.weixin.qq.com 添加

### Step 2：三路并行搜索（每次必须全部执行）
- **第一路 Tavily**：深度搜索书籍核心资料（英文+中文），降级时用web_search替代
- **第二路 web_search + web_fetch**：豆瓣书评、中文补充
- **第三路 公众号爬虫**：`node scripts/search_wechat.js "{书名} 书评" -n 10`（路径：`~/.workbuddy/skills/wechat-article-search/`）

### Step 2.5：生成10个标题候选（必须等用户选）
- 4种打法：悬念/反常识、数字冲击、对立/冲突、情感/代入
- 每条≤20字
- 用户选定后才能进入Step 3

### Step 3：写文章
**人设**：「小胡」——30岁武汉人，新媒体运营+读书博主，睡前通勤读书，偏爱历史/社科/地缘政治

**5种书籍类型+模板**：
| 类型 | 配色 | 开篇方式 |
|------|------|---------|
| A.商业/经济/投资 | 深蓝#0f172a+橙#f97316 | 数字冲击 |
| B.历史/传记/政治 | 深棕#1c0a00+金#d4a017 | 历史困局 |
| C.科技/未来/社会 | 暗黑#0d1117+青绿#06b6d4 | 冲突悬念 |
| D.哲学/心理/认知 | 深紫#1e1b4b+浅金#fbbf24 | 自我困惑 |
| E.社会/人文/生死 | 深绿#14532d+米白#fefce8 | 真实场景 |

**HTML关键规则**：用`<table>`做卡片背景（不用`<div>`，因为微信编辑器会过滤div的背景色），每个类型有独立的章节标题、书籍信息卡、数据卡、对比卡、金句收尾卡HTML模板。

**Step 3.3**：humanizer 润色去AI痕迹
**Step 3.4**：图文设计规范技能生成3张配图（2张内容图+1张文末总结卡），嵌入文章

### Step 4：生成封面和头图
```bash
python gen_images.py --title "书名" --author "作者" --publisher "出版社" --date "YYYY.MM" --theme type_a --cover cover.png --banner banner.png
```

### Step 5：上传并推草稿箱
```bash
python publish_to_wechat.py --appid wx51959e576090835d --secret <from wechat_api.md> --title "标题" --digest "摘要" --content article.html --cover cover.png --banner banner.png
```
自动替换 `{{BANNER_URL}}`、`{{IMG1_URL}}`、`{{IMG2_URL}}`、`{{SUMMARY_URL}}` 占位符

### Step 6：告知用户去草稿箱手动点「发表」

## 已知路径差异
- SKILL.md 中部分脚本路径写的是 `wechat-book-publisher`，实际目录名是 `公众号写作`，调用时用实际路径
- Step 5 的 `--secret` 以 `references/wechat_api.md` 中的值为准（`e92c7d484837ee9b41de923b261afdcf`）
- `--cover` 和 `--banner` 的输出目录统一用 `D:\Output\图文卡片\`

## 依赖
- Pillow（`pip install Pillow`）
- Tavily MCP（搜索增强，待配置）
- 关联skills：humanizer、图文设计规范、wechat-article-search（均在 `~/.workbuddy/skills/` 下）

## 触发词
"发书单"、"帮我写读书分享"、"发公众号"、"写读书文章"、"公众号写作"、提供书名+作者要求发布
