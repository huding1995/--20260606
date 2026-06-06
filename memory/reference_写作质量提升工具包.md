# 写作质量提升 — 全量技能与工具调研（2026-06-06）

## 调研范围
- `~/.workbuddy/skills-marketplace/skills/` 230+ 技能目录
- `~/.workbuddy/skills/` 30+ 本地技能
- GitHub 公众号/写作相关开源项目 20+ 次搜索
- agentskills.so 全站写作类技能
- MCP Market 写作类工具

---

## 一、已选方案（当前优先安装）

### ① khazix-writer（公众号长文个人风格写作）
- **位置**：`~/.workbuddy/skills-marketplace/skills/khazix-writer/SKILL.md`
- **状态**：市场已有，待安装到 `~/.claude/skills/`
- **核心价值**：
  - HKR 选题质检（Happy有趣 / Knowledge有信息量 / Resonance有共鸣）
  - 18 种风格技巧（节奏打断、省略号制造停顿、契诃夫之枪回环呼应、层层剥开修辞等）
  - 4 层自检系统（L1硬规则→L2风格一致性→L3内容质量→L4活人感终审）
  - 绝对禁区清单（禁用"说白了""本质上""值得注意的是""综上所述"及冒号/破折号/双引号）
  - 5 种文章原型（调查实验型/产品体验型/现象解读型/工具分享型/方法论分享型）
- **解决什么**：文章"太顺了"的问题——有节奏、有打断、有活人感

### ② chinese-writing（中文写作指南）
- **位置**：https://agentskills.so/zh/skills/miantiao-me-aigc-weekly-chinese-writing
- **状态**：待从 agentskills.so 安装
- **核心价值**：
  - 中文原生去 AI 味六原则（简单、人性化、清晰）
  - 中英文混排空格规范
  - 快速自查清单（写完扫一遍就知道哪里要改）
  - 周刊/博客文章结构模板
- **解决什么**：替代现有 humanizer（英文维基百科那套对中文不够对症）

---

## 二、下一梯队备选（后续按需加装）

### Viral_Writer_Skill（11 维内容洞见引擎）
- **URL**：https://github.com/nashsu/Viral_Writer_Skill
- **Stars**：~194
- **核心**：写作前过 11 个维度——5 种说服策略/6 种情绪触发点/金句位置/情感曲线设计/表层-中层-深层情绪层次
- **实测数据**：A/B 测试通过率 100% vs 不用 skill 的 38%
- **何时用**：当 khazix-writer 跑顺后，觉得"角度还不够深"，加这个在 §A3 和 §W2 之间

### WRITING.md（反伪具体性 + 模式破除）
- **URL**：https://github.com/Anbeeld/WRITING.md
- **Stars**：~279
- **核心**：体裁感知/反伪具体性（禁止"很多人认为"这种假引用）/模式破除（三段全是"观点→举例→总结"必须打破）
- **三种尺寸**：完整版 4400 词 / 紧凑版 1200 词 / 迷你版 240 词
- **何时用**：紧凑版可直接嵌入 §W2 写作 prompt 当底线规则

### content-ops（专家评审评分引擎）
- **位置**：`~/.workbuddy/skills-marketplace/skills/content-ops/SKILL.md`
- **状态**：市场已有
- **核心**：自动组建 7-10 人专家评审面板，多维度打分，递归迭代至 90+（最多 3 轮）
- **何时用**：§W3 之后、§W4 之前——推草稿箱前最后一道质检闸门

### writing-harness（三级品质闸门）
- **URL**：https://github.com/scandnavik/writing-harness
- **核心**：S0 输入闸（必须有真实素材）→ S1 机械闸（Python exit code 不通过=失败）→ S2 判断闸（5 道自答题贴回文档）
- **何时用**：品质法制化的终极方案，前几个跑顺后再考虑

### Humanizer-zh（中文去 AI 味增强版）
- **URL**：https://github.com/op7418/Humanizer-zh
- **Stars**：~8,366
- **核心**：24 项 AI 痕迹检测，4 大纠错模式，7 篇真人文章风格 DNA 可注入
- **安装**：`npx skills add` 一键安装
- **何时用**：如果 chinese-writing 的去 AI 味力度不够，换这个

---

## 三、本地已有的写作相关技能（可直接调用）

| 技能 | 位置 | 核心能力 |
|------|------|---------|
| **humanizer** | `~/.workbuddy/skills/humanizer/` | 英文维基百科 AI 痕迹指南，当前在用，计划被 chinese-writing 替代 |
| **书籍文案** | `~/.workbuddy/skills/书籍文案/` | 3G 文案法则 + 8 个爆款框架（数字震慑/时间轴预言/冷静忠告/历史现场还原等） |
| **写书的图文文案** | `~/.workbuddy/skills/写书的图文文案/` | 三路搜索→框架匹配→双版本对比文案（完整3G版 vs 无3G对照版） |
| **通用写作** | `~/.workbuddy/skills/通用写作/` | 渠道自适应输出（公众号/小红书/微博/抖音），底层同图书公众号写作 |
| **微信公众号文章发布** | `~/.workbuddy/skills/微信公众号文章发布/` | 刘润公众号写作风格完整拆解（结构模板、语言特征） |
| **content-factory** | `~/.workbuddy/skills-marketplace/skills/content-factory/` | 5 Agent 角色（Writer/Editor/Remixer/Scriptwriter/Headline Machine） |
| **fbs-bookwriter** | `~/.workbuddy/skills-marketplace/skills/fbs-bookwriter/` | S/P/C/B 四层质检（句/段/章/篇），通过需 ≥7.5 |
| **marketing-mode** | `~/.workbuddy/skills/marketing-mode/` | 23 个营销学科，含 PAS/AIDA 文案框架 + 7 轮文案编辑审查 |
| **图文设计规范** | `~/.workbuddy/skills/图文设计规范/` | 20 种视觉风格 × 21 种信息布局，公众号配图模式 |

---

## 四、GitHub 优质项目速查表

### 写作方法论类
| 项目 | Stars | 一句话 | URL |
|------|-------|--------|-----|
| **inside-lago-voice-skill** | ~296 | 7 段式反向工程个人写作 DNA，不是让 AI 写得比你好，而是写得像你 | https://github.com/getlago/inside-lago-voice-skill |
| **De-AI-Prompt-Enhancer** | ~345 | style_audit.js 机械审计脚本，风格复刻+去 AI 味双模式 | https://github.com/OUBIGFA/De-AI-Prompt-Enhancer-Writer-Booster-SKILL |
| **awesome-ai-research-writing** | ~10,000+ | 学术写作 Prompt 库（MSRA/北大等硕博实战），含去 AI 味/逻辑检查等 11 个模板 | https://github.com/Leey21/awesome-ai-research-writing |
| **generate_article** | 未公开 | 大量可直接复制的 Prompt 模板，含"中文写作专家"角色和"去 AI 味儿"专用 prompt | https://github.com/gzlliyu/generate_article |

### 公众号全流程类
| 项目 | Stars | 一句话 | URL |
|------|-------|--------|-----|
| **wechat-writing-team** | 新晋 | 访谈挖掘→四轮审校→配图导演，最完整的全链路方案 | https://github.com/DavidLam-oss/wechat-writing-team |
| **wechat-publisher** | 74 | 选题搜索→撰写→配图→发布，一条命令全流程 | https://github.com/jiji262/wechat-publisher |
| **baoyu-skills** | ~19,700 | 封面 540+ 组合/配图 25 风格/排版/一键发布，模块化 Skill | https://github.com/JimLiu/baoyu-skills |
| **simonwong/writing-skills** | 活跃 | 收集→分析→创作→打磨，5 大核心 skill（compose/rewrite/style-extract/material-ingest/title-gen） | https://github.com/simonwong/writing-skills |
| **wewrite** | ~1,596 | Claude Code Skill，7 层去 AI 痕迹，16 套主题 | https://github.com/oaker-io/wewrite |

### 排版/发布类
| 项目 | Stars | 一句话 | URL |
|------|-------|--------|-----|
| **doocs/md** | ~13k | 微信 Markdown 编辑器，MCP Server 已就绪 | https://github.com/doocs/md |
| **wenyan（文颜）** | ~1,006 | 多平台发布（公众号/知乎/头条/掘金/Medium），MCP 版本 1,225+ 星 | https://github.com/caol64/wenyan |
| **bm.md** | 较新 | 14 种样式+14 种代码主题，CLI+REST API+MCP 协议 | https://github.com/miantiao-me/bm.md |
| **autocorrect** | ~1,481 | Rust CJK 排版 Linter，自动纠正中英文空格/标点，VS Code/GitHub Action/IDE 插件 | https://github.com/huacnlee/autocorrect |
| **chinese-copywriting-guidelines** | ~15,420 | 中文文案排版规范，Apple 中国/Microsoft 中国采用 | https://github.com/sparanoid/chinese-copywriting-guidelines |

### 品质控制类
| 项目 | Stars | 一句话 | URL |
|------|-------|--------|-----|
| **lucid-lint** | 未公开 | 基于认知负荷研究的散文可读性检查器，CI-native | https://github.com/bastien-gallay/lucid-lint |
| **fengyun-publish** | 高星 | 19 步工业级流水线，三轨 Critic 投票评审+gate 门控 | https://github.com/duliangkuan/fengyun-publish |

---

## 五、agentskills.so 写作类技能速查

| 技能 | 作者 | 核心 | 适用性 |
|------|------|------|--------|
| **chinese-writing** | miantiao-me | 中文去 AI 味六原则+周刊模板+自查清单 | ⭐⭐⭐⭐⭐ 已选中 |
| **writing-styles-juejin** | hairyf | 6 种技术文章类型模板，掘金风格 | ⭐⭐⭐⭐ |
| **tech-article-writer** | smallnest | 干货=高信息密度+零废话+可执行性，禁用词清单 | ⭐⭐⭐ |
| **writing-skills** | zenobi-us | 通用写作，偏英文，需本地化 | ⭐⭐ |

---

## 六、核心洞察（来自本轮调研）

1. **写作界正从"Prompt 模板"转向"Agent Skill"范式**。最早的只给一段 prompt 贴进去用，现在主流是完整的、带自检清单的、可持续迭代的 Skill 文件。

2. **"去 AI 味"是一个独立的高度受重视的子领域**。Humanizer-zh(8366星)、De-AI-Prompt-Enhancer、writing-harness 等项目表明，社区核心痛点不是"AI 写得不够好"，而是"AI 写得不像人"。

3. **中文写作生态已形成完整开源工具链**。从素材积累→风格提取→创作→品质审计→去 AI 味→标题优化，全链路都有成熟方案。

4. **卡兹克风格（khazix-writer）是中文公众号写作领域影响力最大的开源方法论**，打磨三年后开源，行业影响力极大。

5. **品质控制的最高形态是机械闸门**（writing-harness 的 exit code 机制），比 prompt 层面的自查更可靠——因为 prompt 自查可以被模型绕过，exit code 不会。
