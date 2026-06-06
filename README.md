# 图书公众号写作 Skill

一键生成微信公众号读书分享文章，两个入口：

- **🅰️ 无目标书** → 自动抓热榜 → 筛选题 → 匹配推荐书 → 写文章 → 推草稿箱
- **🅱️ 有目标书** → 四路搜索(公众号爬虫+Tavily+web_search+热点) → 写文章 → 推草稿箱

## 技能包结构

```
skills/图书公众号写作/SKILL.md    # 完整写作+发布流程
commands/图书公众号写作.md          # 斜杠命令入口
scripts/publish_to_wechat.py       # 微信 API：上传图片+推草稿箱
scripts/gen_images.py              # Pillow 生成封面图（备用）
scripts/wechat_api.md              # AppID/AppSecret/API文档
memory/                            # 参考记忆文件
```

## 依赖技能

| 技能 | 用途 | 安装方式 |
|------|------|---------|
| humanizer | 去AI味第一道——逐句修改 | 已内置 |
| chinese-writing | 中文专项扫尾 | agentskills.so |
| humanizer-zh | 终审杀虫 | npx skills add op7418/Humanizer-zh |
| khazix-writer | 公众号长文风格技巧 | 已内置 |
| baoyu-image-gen | AI封面+配图(DashScope) | npx skills add JimLiu/baoyu-skills |
| baoyu-markdown-to-html | MD→微信安全HTML | 同上 |

## 安装

将 `skills/图书公众号写作/` 放到 `~/.claude/skills/`，`commands/图书公众号写作.md` 放到 `~/.claude/commands/`。

打 `/图书公众号写作` 即可启动。
