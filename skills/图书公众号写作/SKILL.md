---
name: 图书公众号写作
description: >
  公众号读书分享文章自动写作+发布。支持两个入口：给书名写书评（融合热点），或无参数自动抓热榜+匹配推荐书。
  Trigger phrases: "发书单", "写读书分享", "发公众号", "/图书公众号写作", "抓热点", "今天写什么", "推荐选题"
---

# 图书公众号写作 — 全流程自动化

## 概述

两个入口，一条流水线：

| 入口 | 怎么触发 | 流程 |
|------|---------|------|
| **路径 A：书入口** | 你给书名（如 `/图书公众号写作 《芯片战争》`） | 搜书 + 搜该书相关热点 → 标题 → 写文章（书×热点融合） |
| **路径 B：热点入口** | 只打命令不传参数（如 `/图书公众号写作`） | 爬热榜 → AI 筛 5 条选题 → 你选 → 匹配一本书 → 标题 → 写文章（以荐书结尾） |

两路最终都汇入相同的写作+发布流水线，文章推进草稿箱，你去点「发表」。

---

## Step 0：入口判断

- **用户提供了书名** → 走路径 A（跳 §A1）
- **用户未提供书名**（只说"抓热点""今天写什么"或空参数）→ 走路径 B（跳 §B1）

---

## 路径 A：书入口

### §A1 检查 IP 白名单

用 `web_fetch` 获取当前 IP：`https://api4.my-ip.io/ip`

**已信任 IP（白名单，跳过确认）**：
- 8.136.19.44 / 42.98.221.66 / 117.151.101.10 / 211.72.235.82 / 218.102.255.65
- 219.79.18.202 / 117.151.100.156 / 203.198.11.1 / 203.198.11.74 / 119.237.242.229

当前 IP 在列表中 → 直接继续。不在 → 告知用户去 mp.weixin.qq.com 添加，等待确认后继续。

### §A2 四路并行搜索（前三路来自图文机修订版，第四路为本书专属）

**⚠️ 三路必须全部跑完，缺一不可。每条路抓取的信息维度不同，互补而非冗余。三条路同时并发执行。**

---

##### 路线A：公众号爬虫

```bash
cd C:\Users\Administrator\.workbuddy\skills\wechat-article-search
node scripts/search_wechat.js "{书名}" -n 10
```

提取：读者共鸣强的角度、可借鉴的钩子句、整体情绪基调。

---

##### 路线B：Tavily 搜索（⚠️ 必须执行，不可跳过，不可用 web_search 替代）

**两步执行：**

```bash
# 步骤1：确保依赖安装
pip install tavily-python 2>&1 | tail -3

# 步骤2：从 settings.json 提取 API key 并执行搜索
python "C:\Users\Administrator\.workbuddy\skills-marketplace\skills\tavily\scripts\tavily_search.py" \
  "{书名} {作者} 书评 核心观点" \
  --api-key "$(python -c "import json; d=json.load(open(r'C:\Users\Administrator\.claude\settings.json')); print(d['mcpServers']['tavily']['env']['TAVILY_API_KEY'])")" \
  --max-results 10 --json

# 英文搜索（第二波）
python "C:\Users\Administrator\.workbuddy\skills-marketplace\skills\tavily\scripts\tavily_search.py" \
  "{英文书名} book review key insights summary" \
  --api-key "$(python -c "import json; d=json.load(open(r'C:\Users\Administrator\.claude\settings.json')); print(d['mcpServers']['tavily']['env']['TAVILY_API_KEY'])")" \
  --max-results 10 --json
```

**API key 位置：** `C:\Users\Administrator\.claude\settings.json` → `mcpServers.tavily.env.TAVILY_API_KEY`

提取：书籍核心论点/金句、作者背景、写作动机、豆瓣/媒体评价中的高频词。

---

##### 路线C：web_search

使用 `web_search` 搜索两轮：

```
搜索1："{书名} 读后感 site:douban.com OR site:zhihu.com"
搜索2："{书名} {作者} 出版 核心内容"
```

如有豆瓣链接，用 `web_fetch` 抓取书页（评分、简介、热门短评）。

提取：读者真实反馈中的共鸣点、争议点、书中被频繁引用的具体细节/数字/案例。

---

##### 路线D（第四路，本技能专属）——搜该书主题的当下热点：

使用 `web_search`：`"{书名核心主题} 热点 2026"` + `"{书名核心主题} 最新动态"` — 找这本书讨论的核心话题在当下有什么热点事件。

---

##### 三路搜索执行确认清单（逐项打勾，缺一不可）：

- [ ] 路线A：公众号爬虫已执行并返回 ≥5 篇文章（空则换关键词重试一次；两次都空则跳过）
- [ ] 路线B：Tavily 搜索已执行（含 API key 提取 + 依赖安装 + 中英文两轮）
- [ ] 路线C：web_search 两轮搜索已执行（读后感 + 书籍信息确认）
- [ ] 路线D：web_search 热点搜索已执行
- [ ] 搜索完成 → 整合为一份素材笔记，直接进入下一步

##### 三路冲突裁判规则：
- 优先以公众号爬虫为准（反映真实读者情绪）
- 公众号结果不足时以 Tavily 为主
- web_search 的争议/反对声作为补充素材

### §A3 生成 10 个标题

融合「书的核心观点 × 当下热点」，按 4 种打法各出若干条（悬念/数字/冲突/情感），每条 ≤20 字。编号 1-10，每条注明打法类型。

**必须等用户选定标题后，才进入共享写作流水线。**

---

## 路径 B：热点入口

### §B1 抓取今日热点

```bash
cd C:\Users\Administrator\WorkBuddy\TrendRadar
python -m trendradar.main --mode current
```

读取 `output/` 下的最新数据（HTML 报告或 SQLite）。

**降级**：TrendRadar 不可用时，用 `web_search "今日热点 热搜 2026"` + `web_search "{当前日期} 热门话题"` 获取热点列表。

### §B2 AI 选题过滤

用以下角色和标准筛出 **5 条选题**：

**筛选标准**（匹配小胡偏好）：
- ⭐⭐⭐⭐⭐ 历史重新评价/反转、东亚社会对比
- ⭐⭐⭐⭐ 中国社会议题、地缘政治、财经故事
- ⭐⭐⭐ 人物传记、科技社会影响
- ✂️ 剔除：纯娱乐八卦、鸡汤、无信息增量的热搜

**每条选题输出**：
```
序号. 选题标题（8字内）
- 热点来源：[平台] 热点简述
- 推荐理由：为什么适合小胡写（30字内）
- 写作角度：切入点（40字内）
- 传播潜力：⭐×N
```

### §B3 用户选择 + 匹配推荐书

**停一次，等用户选 1 条。**

用户选定后，为该选题搜索相关资料 + **匹配一本推荐书**：

```
web_search "{选题关键词} 推荐书 豆瓣"
web_search "{选题关键词} 相关书籍"
```

从搜索结果中选出最匹配的 1 本书，给出：书名、作者、一句话推荐理由。**告知用户匹配了哪本书，确认后再继续。**

### §B4 搜书资料

对匹配的书跑 §A2 的路线A+B+C（公众号爬虫 + Tavily + web_search），拿到书的详细素材。不需要跑路线D（热点搜索——热点本身就是这条路径的起点）。

### §B5 生成 10 个标题

角度：**从热点切入，引出书的观点，以推荐这本书结尾**。4 种打法，每条 ≤20 字。

**必须等用户选定标题后，才进入共享写作流水线。**

---

## 共享写作流水线（A/B 汇合）

### §W1 判断书籍类型

| 类型 | 标识词 | 配色 | --theme |
|------|--------|------|---------|
| A. 商业/经济/投资 | 钱、决策、系统、成功 | 深蓝#0f172a+橙#f97316 | type_a |
| B. 历史/传记/政治 | 历史、权力、时代、人物 | 深棕#1c0a00+金#d4a017 | type_b |
| C. 科技/未来/社会 | 技术、趋势、颠覆、未来 | 暗黑#0d1117+青绿#06b6d4 | type_c |
| D. 哲学/心理/认知 | 思维、心理、认知、自我 | 深紫#1e1b4b+浅金#fbbf24 | type_d |
| E. 社会/人文/生死 | 生命、社会、情感、沉重 | 深绿#14532d+米白#fefce8 | type_e |

### §W2 按「小胡」人设写文章（集成 khazix-writer + chinese-writing）

**加载写作技能**：写作前必须同时加载 `khazix-writer` 和 `chinese-writing`。两个技能在写作全程生效：
- `khazix-writer` 管文风、节奏、活人感
- `chinese-writing` 管中文规范、去套路、清晰度

---

**人设**：30岁武汉人，新媒体运营+读书博主。睡前通勤读书，偏爱历史/社科/财经/地缘。不激动不端着，敢质疑，提问让读者自己想。

---

#### 写作时严格遵守以下规则（来自 khazix-writer）

**核心价值观**：
- 讲人话、像个活人。AI 时代最稀缺的是"活人感"。大胆使用"我觉得""我认为"
- 真诚是唯一的捷径。如果书有缺点就直接说，不懂就大方承认
- 有所为有所不为。不追逐违背价值观的流量

**绝对禁区（写作时不得出现以下任何内容）**：
```
禁用词：说白了、本质上、换句话说、值得注意的是、综上所述、此外、然而、首先…其次…最后、毋庸置疑
禁用标点：冒号（：）、破折号（——）、双引号（""）
禁用句式："不仅…而且…""本书深刻揭示了""这不仅是一次…更是""这标志着""为…奠定基础"
禁用写作模式：教科书式开头、假设性例子、空泛工具名、通用正面结论
```

**风格技巧（必须运用，不能全篇文章节奏一致）**：
- 节奏打断：连续三段"观点→举例→总结"后，第四段必须打破模式（短句冲击、突然反问、或一段只有一句话）
- 句子长度：故意混合极短句（3-5字）和长句（30字+），不可整篇均匀
- 省略号/问号："……""？？？"可以偶尔使用表达真实语气
- 回环呼应（契诃夫之枪）：开头提到的一个细节，结尾要扣回来
- 层层剥开：不要三段式，像剥洋葱一样一层一层深入
- 谦逊铺垫法：说到深刻观点前先卸掉傲慢感（"我可能想多了""不完全确定，但……"）
- 读者直呼法：偶尔直接对读者说话（"你看""你想想""你说呢"）

**写完一章，立即自问（4 层自检）**：
- L1 硬规则：有没有禁用的词、标点、句式？→ 有就删
- L2 风格一致：这段的语气跟前后一致吗？不像突然换人写的？
- L3 内容质量：这段讲的事有没有具体场景支撑？有没有假引用、假数据？
- L4 活人感：这段读起来像一个真人在跟朋友聊天，还是像 AI 在输出信息？

---

#### 写作时严格遵守以下规范（来自 chinese-writing）

**去 AI 味六原则（每写一段都对照）**：
1. 删除填充短语：「值得注意的是」「首先」「此外」等拐杖词，直接另起一句
2. 打破公式结构：避免二元对比、三段式列举（两项或四项更自然）
3. 变化节奏：长短句混合，段落结尾多样化
4. 信任读者：直接陈述，跳过软化、辩解和手把手引导
5. 删除金句：如果听起来像可引用的语句，重写它
6. 具体细节优先：「豆瓣有 2300 人打了 7.3 分」优于「广受好评」

**AI 词汇替换表（写作时就用这些词，不要写出左列的词）**：
- 至关重要 → 重要/关键
- 深入探讨 → 讨论/分析
- 充满活力 → 活跃/直接删掉
- 宝贵的 → 有用的/直接删掉
- 展现了 → 显示/表明（或直接用事实代替）

**人称规范**：全文用"你"和"我"对话——资讯用"你"，观点用"我"

---

**文章结构**（1500-2500字）：
1. **开篇**（100-150字）：路径A用"热点引子"引入书中观点；路径B用"热点事件"开篇。第一句必须是钩子——不是"本书介绍了"，而是一个具体的场景、对话、或反常识的数字
2. **书籍信息卡**：书名、作者、出版社、豆瓣评分，一句话说清这书解决什么问题
3. **核心内容**（2-3章，每章300-400字）：每章一个核心观点，穿插对应类型的卡片。每章至少一句可截图转发
4. **结尾**（100-150字）：
   - 路径A：热点对照下的新思考 → 金句 → 开放问题
   - 路径B：这本书为什么值得读 → 金句 → 开放问题
   - 结尾问题必须是真正在想的问题，不是为了互动而互动

### HTML 规范（融合方案：Markdown 正文 + 手写 HTML 卡片）

**核心理念**：正文用 Markdown 写（快），卡片手写 `<table>` 嵌入 Markdown（精致）。baoyu-markdown-to-html 转 HTML 时自动套主题样式，内嵌的 `<table>` 卡片原样保留。

**工作流**：
```
写 Markdown 正文
    ↓ 需要卡片时，直接在 Markdown 里插入手写 <table> HTML
    ↓
baoyu-markdown-to-html --theme default 一键转 HTML
    → 正文自动获得：标题样式、段间距、行高、粗体强调色、分割线
    → 内嵌 <table> 卡片不受影响，原样保留
```

**微信 HTML 硬规则**：
禁止：`linear-gradient`、`border-radius`、`position:absolute/fixed`、`float`、`z-index`。
可用：`background-color`（在 table 上）、`padding`、`border-left`、`color`、`font-size`、`font-weight`、`line-height`、`text-align`、`margin`。

**⛔ 头图占位（强制，不可遗漏）**：Markdown 文件的**第一行**必须是：

```
![封面]({{BANNER_URL}})
```

baoyu 转 HTML 时自动渲染为 `<img src="{{BANNER_URL}}">`，`publish_to_wechat.py` 上传头图后自动替换为微信 CDN 地址。

**验证方法**：写完 Markdown 后，确认文件第一行就是 `![封面]({{BANNER_URL}})`。如果不是，头图不会显示。

卡片模板按书籍类型的配色套用[五种类型的完整 HTML 模板](#html-templates)，**直接写在 Markdown 文件里**（Markdown 解析器不会动 `<table>` 标签）。

### §W3 三阶段去 AI 味（⚠️ 强制执行，跳过任何一步 = 流程中断，不得进入 §W4）

**执行方式**：每一步都通过 `use_skill("技能名")` 真正加载技能，然后把**文章完整正文**（去掉 `<table>` 卡片，保留纯文字段落）粘贴给它。等它返回改写结果，再把卡片嵌回去。

**执行顺序**：第一道 humanizer（主攻手，逐段大改）→ 第二道 chinese-writing（中文补刀）→ 第三道 humanizer-zh（终审杀虫）。

**⛔ 严禁以下行为**：
- 在脑子里过一遍清单就当"改过了"
- 跳过 use_skill() 调用，自己凭记忆写几条规则
- 以"文章已经够好了"为理由跳过任何一道

---

**第一阶段：主编辑（原始 humanizer）—— 真正的逐句修改**

---

**第一阶段：主编辑（原始 humanizer）—— 真正的逐句修改**

加载 `humanizer` 技能（`~/.workbuddy/skills/humanizer/`），将文章正文作为输入传入。

```
use_skill("humanizer")
```

这个技能的工作方式：读全文 → 识别 AI 痕迹 → **直接动手改**。

它会逐段扫描以下 9 类模式并重写有问题的地方：

| 模式 | 检测对象 | 怎么改 |
|------|---------|--------|
| 夸大象征意义 | "标志着""关键转折点""为……奠定基础" | 直接陈述事实 |
| 推销性语言 | "充满活力""令人叹为观止""开创性" | 用具体描述替代 |
| 浅层 -ing 分析 | "反映了""象征着""彰显了" | 删除，让事实说话 |
| 模糊归因 | "专家认为""行业报告显示" | 给具体来源或删除 |
| 破折号滥用 | 每段都有"——" | 改用逗号或拆句 |
| 三段式 | "不仅……而且……""第一……第二……第三" | 打破为不规整结构 |
| AI 高频词 | "至关重要""深入探讨""此外""值得注意" | 替换为普通词或直接删除 |
| 否定式排比 | "这不仅仅是……而是……" | 直接陈述 |
| 过多连接词 | "然而""因此""此外"每段都出现 | 删掉，让句子自然衔接 |

**它不只检测问题——它会把有问题的段落重写成自然的中文。**

---

**第二阶段：中文专项扫尾（chinese-writing）**

humanizer 改完后，加载 `chinese-writing` 做中文专项检查：

```
use_skill("chinese-writing")
```

针对中文特有的 AI 痕迹补充修正——中英文空格、AI 词汇替换表（至关重要→重要/关键）、人称一致性、段落节奏。

**第三阶段：终审杀虫（Humanizer-zh）**

前两步完成后，加载 `humanizer-zh` 做最后一轮深度扫描：

```
use_skill("humanizer-zh")
```

重点抓漏网之鱼：协作痕迹（"希望这有帮助""当然！"）、谄媚语气、残留的破折号和粗体滥用。

---

> ⚠️ 三个技能只处理正文文字，不动 HTML 标签和 `<table>` 卡片结构。改完后大声朗读全文，不自然的地方再手动微调。

### §W3.5 标题优化（基于终稿出 5 个标题，带预估 CTR）

文章润色完成后，基于**文章里最具体的一句话或一个场景**，重新生成 5 个标题候选。

**为什么放在这里而不是开头**：动笔前对内容的理解是最浅的。文章写完、润色完，才真正知道这篇文章在说什么——最好的标题应该从终稿里长出来。

---

**生成规则**：按 4 种打法各出 1-2 条，总计 5 条。每条 ≤20 字。

| 打法 | 逻辑 | CTR 权重 |
|------|------|---------|
| 悬念/反常识 | 颠覆读者预期，制造"想看答案"的冲动 | +25% |
| 数字冲击 | 用具体数字制造量级感 | +20% |
| 对立/冲突 | 两种力量的正面碰撞 | +20% |
| 情感/代入 | 让读者觉得"这说的就是我" | +15% |

**预估 CTR 公式**（用相对值排序，不是绝对值）：
- 基础分 = 60
- 含具体数字 +15
- 含反常识/冲突 +15
- 含痛点情绪词（爸/妈/钱/输/骂）+10
- ≤12 字 +5
- 有明确对象（人名/品牌/书名）+5
- 标题做作/标题党感 -20

**输出格式**：
```
📌 5 个标题候选（基于终稿优化）—— 请选一个：

1. 标题文字（≤20字）
   🎯 预估CTR: ████████░░ 82 | 悬念型

2. 标题文字（≤20字）
   🎯 预估CTR: ███████░░░ 75 | 数字冲击型

3. ...
```

**必须停在这里等用户选择。** 用户可以选新标题、保留原标题、或要求调整方向。

### §W4 生成封面 + 配图（AI 生图，DashScope / z-image-turbo）

**后端**：`baoyu-image-gen` → DashScope `z-image-turbo`（阿里云百炼）。
**环境变量**：`DASHSCOPE_API_KEY` 已持久化于 Windows 环境变量。
**配置**：`~/.baoyu-skills/baoyu-image-gen/EXTEND.md`

#### 图片清单（每篇文章 4 张）

| 图片 | 用途 | 比例 | 说明 |
|------|------|------|------|
| cover.png | 封面 + 头图（同一张） | 2.35:1 | 推草稿箱 `--cover` 和 `--banner` 用同一张 |
| img1.png | 文中配图 #1 | 16:9 | 插在第一章节之后 |
| img2.png | 文中配图 #2 | 16:9 | 插在第二章节之后 |
| img3.png | 文中配图 #3 | 16:9 | 插在金句收尾卡或结尾段落之前 |

#### ⛔ 配图硬规则（必须遵守）

**规则一：封面/头图绝不含文字**
prompt 必须带：`no text, no words, no letters, no typography, no labels, no titles`

**规则二：不画具体人物（特别是名人）**
AI 永远画不像已知人物（黄仁勋、乔布斯等），画出来必然不像且廉价。
- ❌ 禁止：`Jensen Huang`, `Huang Renxun`, `a man with glasses`, 任何指向具体名人的描述
- ✅ 允许：抽象隐喻（光、曲线、空椅子）、场景氛围（昏暗宿舍一角、暖光下的桌面）、情绪化构图（金色上升线条、断裂又拼接的几何体）

**规则三：配图扣合文章情绪而非图解内容**
不是"把文章里写的东西画出来"，而是"给那段文字配一个情绪背景"。

**规则四：公众号规范**
- `z-image-turbo` 不支持自定义尺寸 → 生成后手动裁切到公众号比例
- 所有图片必须通过 `uploadimg` 接口上传到微信 CDN 后才能插入 Markdown
- Markdown 插图格式：`![描述](微信CDN地址)`

#### 执行命令

```bash
# 封面/头图（2.35:1）
export DASHSCOPE_API_KEY="sk-xxx"
npx -y bun {baoyu-image-gen}/scripts/main.ts \
  --prompt "Abstract atmospheric composition, [配色氛围], no text, no people, literary magazine cover style" \
  --image cover.png --provider dashscope --model z-image-turbo --ar 2.35:1

# 文中配图（16:9，3张）
npx -y bun {baoyu-image-gen}/scripts/main.ts \
  --prompt "[场景/隐喻描述], no text, no recognizable people, cinematic, [色调]" \
  --image imgN.png --provider dashscope --model z-image-turbo --ar 16:9
```

#### 上传配图到微信 CDN

生成完 3 张配图后，逐个调用 `uploadimg` 接口上传，拿到 `mmbiz.qpic.cn` URL，替换 Markdown 中的 `![描述](placeholder)` 为 `![描述](微信CDN地址)`。

封面图用 `add_material`（永久素材）上传，头图用 `uploadimg` 上传。

### §W5 推送草稿箱

读取 `C:\Users\Administrator\.workbuddy\skills\公众号写作\references\wechat_api.md` 获取 AppID/AppSecret。

```bash
python C:\Users\Administrator\.workbuddy\skills\公众号写作\scripts\publish_to_wechat.py \
  --appid wx51959e576090835d \
  --secret {从 wechat_api.md 读取} \
  --title "选定的标题" \
  --digest "一句话摘要（≤17字）" \
  --content "D:\Output\图文卡片\{文件名}.html" \
  --cover "D:\Output\图文卡片\{文件名}_cover.png" \
  --banner "D:\Output\图文卡片\{文件名}_banner.png"
```

**字段限制**：title ≤ 64字节（约20字），digest ≤ 54字节（约17字）。

脚本自动：获取 token → 上传封面(永久素材) → 上传头图(CDN URL) → 替换 `{{BANNER_URL}}` → 推草稿。

### §W6 告知完成

```
✅ 文章已推送到草稿箱！
请登录 mp.weixin.qq.com → 内容与互动 → 草稿箱
找到《{书名}》，预览确认后点「发表」即可上线。
```

---

## 五种类型 HTML 模板参考

### A 型：商业/经济/投资

章节标题：`<table ... style="border-left:4px solid #f97316;">`（深蓝字 #0f172a）
分节符：`<p style="...color:#f97316;">— ◆ —</p>`

**书籍信息卡**：
```html
<table cellpadding="0" cellspacing="0" border="0" width="100%" style="background-color:#eff6ff;border-left:4px solid #f97316;margin-bottom:16px;">
  <tr><td style="padding:16px 20px;">
    <strong style="color:#0f172a;font-size:15px;">📚 《书名》</strong><br/>
    <span style="font-size:13px;color:#1d4ed8;">作者 · 出版社 · 年份</span><br/>
    <span style="font-size:12px;color:#3b82f6;">豆瓣评分 · 一句话简介</span>
  </td></tr>
</table>
```

**数据/事实卡**：`background-color:#fff7ed; border-left:4px solid #f97316`，橙色强调数字
**对比双栏卡**：左 `#fef2f2` 红边"普通做法" vs 右 `#f0fdf4` 绿边"书中做法"
**操作步骤卡**：`background-color:#0f172a` 深蓝底，橙色编号+白色文字
**金句收尾卡**：`background-color:#0f172a`，白色大字金句 + 橙色副文案

### B 型：历史/传记/政治

章节标题：`border-left:4px solid #d4a017`（深棕字 #1c0a00）
分节符：`color:#d4a017` "— ✦ —"

**书籍信息卡**：`background-color:#fdf8f0; border-left:4px solid #d4a017`
**时代背景卡**：`background-color:#fdf8f0; border-left:4px solid #d4a017`
**人物性格卡**：`background-color:#1c0a00` 深棕底，金色标题 + 米白文字
**历史转折卡**：左 `#fef3c7` 橙边"局面" vs 右 `#fdf8f0` 金边"应对"
**金句收尾卡**：`background-color:#1c0a00`，米白字 + 金色副文案

### C 型：科技/未来/社会

章节标题：`border-left:4px solid #06b6d4`（暗黑字 #0d1117）
分节符：`color:#06b6d4` "— ⟡ —"

**书籍信息卡**：`background-color:#f0f9ff; border-left:4px solid #06b6d4`
**数据震撼卡**：`background-color:#0d1117` 暗黑底，青绿大数字 + 灰白说明
**威胁vs机遇卡**：左 `#fef2f2` 红边"威胁" vs 右 `#f0fdfa` 青绿边"机遇"
**技术逻辑链卡**：`background-color:#f0f9ff; border-left:4px solid #06b6d4`
**金句收尾卡**：`background-color:#0d1117`，白字 + 青绿副文案

### D 型：哲学/心理/认知

章节标题：`border-left:4px solid #7c3aed`（深紫字 #1e1b4b）
分节符：`color:#a78bfa` "— ✦ —"

**书籍信息卡**：`background-color:#faf5ff; border-left:4px solid #7c3aed`
**认知误区卡**：`background-color:#faf5ff; border-left:4px solid #7c3aed`
**概念解析卡**：`background-color:#1e1b4b` 深紫底，浅金标题 + 淡紫文字
**思维实验卡**：`background-color:#faf5ff; border-left:4px solid #a855f7`
**金句收尾卡**：`background-color:#1e1b4b`，淡紫字 + 金色副文案

### E 型：社会/人文/生死

章节标题：`border-left:4px solid #16a34a`（深绿字 #14532d）
分节符：`color:#86efac` "— · · · —"

**书籍信息卡**：`background-color:#f0fdf4; border-left:4px solid #16a34a`
**现实场景卡**：`background-color:#fff7ed; border-left:4px solid #f97316`（橙色左边框）
**多方声音卡**：三色并列（绿支持/黄观望/红顾虑，各 `border-left:3px`）
**深层问题卡**：`background-color:#14532d` 深绿底，浅绿标题 + 米白文字
**金句收尾卡**：`background-color:#14532d`，米白字 + 浅黄副文案

---

## 注意事项

- 微信文章内不能用外部图片链接，必须通过 uploadimg 接口上传后使用微信 CDN URL
- `add_material` 上传永久素材 → 返回 `media_id`（封面用）
- `uploadimg` 上传图文内图片 → 返回 `url`（文章内 `<img>` 用）
- access_token 有效期 2 小时，每次发布前重新获取
- 个人订阅号不支持 `freepublish/submit`，只推草稿箱，需手动点「发表」
- IP 白名单：已信任的 IP 已内置在 SKILL.md 和 publish_to_wechat.py 中

## 关键路径速查

| 资源 | 路径 |
|------|------|
| 公众号写作脚本 | `~/.workbuddy/skills/公众号写作/scripts/` |
| 微信API配置 | `~/.workbuddy/skills/公众号写作/references/wechat_api.md` |
| TrendRadar | `C:\Users\Administrator\WorkBuddy\TrendRadar` |
| 公众号爬虫 | `~/.workbuddy/skills/wechat-article-search/scripts/search_wechat.js` |
| Tavily MCP | 已配置于 `~/.claude/settings.json` |
| 图片输出 | `D:\Output\图文卡片\` |
