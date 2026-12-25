# 大学期末复习精讲 · University Exam Review

一款面向大学理工科及通识课程的 Codex Agent Skill。根据课程 PPT、考试范围、平时作业和参考试题生成结构清晰、可打印的中文期末复习精讲 PDF，帮助学生系统复习课程内容。

## 功能

- **资料整合与范围控制**：优先采用教师公布的考试范围，按课程 PPT 建立知识体系；识别资料缺失并记录来源，缺少考试范围时以 PPT 为主线。
- **知识点精讲**：完整梳理复习范围内的概念、原理、公式、适用条件与必要推导。保留英文专业术语，采用中文讲解。
- **原题与例题**：将参考试题和知识点匹配，收录清晰的原题截图与来源，裁除参考答案及解析；对平时作业和课件例题提供答案与完整解题过程。完全重复的题目合并记录来源。
- **专业数学排版**：优先采用 Typst 或 XeLaTeX，所有数学表达进入数学排版模式，支持分式、积分、矩阵、上下标、多行推导等。
- **ElegantBook 风格**：提供可复用 Typst 样式，包含深色章节标题、浅色定义与定理框、例题框、可跳转目录及页码，适合 A4 打印。
- **断点续传**：按文件、页码批次、章节和生成阶段保存可验证的中间产物，恢复时使用 SHA-256 校验输入、产物和前置依赖，仅重做受影响单元。
- **最终检查**：核查知识点与习题覆盖、公式渲染、题目截图、目录跳转与 PDF 页面排版，通过验证后交付。

## 安装

需要支持 Agent Skills 的 Codex 环境及 Git。Python 3.9 或更新版本用于检查点脚本。以下方法将仓库克隆到全局 Skill 目录，安装前应确保目标目录不存在。

**Windows PowerShell**

```powershell
$skillRoot = if ($env:CODEX_HOME) { Join-Path $env:CODEX_HOME 'skills' } else { Join-Path $env:USERPROFILE '.codex/skills' }
New-Item -ItemType Directory -Path $skillRoot -Force | Out-Null
git clone https://github.com/Fish354xx/university-exam-review.git (Join-Path $skillRoot 'university-exam-review')
```

**macOS / Linux**

```bash
skill_root="${CODEX_HOME:-$HOME/.codex}/skills"
mkdir -p "$skill_root"
git clone https://github.com/Fish354xx/university-exam-review.git "$skill_root/university-exam-review"
```

安装后，新建或重新打开 Codex 会话，在课程项目中输入 `$university-exam-review` 即可调用。已经通过 Git 安装的用户可在该 Skill 目录执行 `git pull` 更新。

### PDF 处理与排版环境

Skill 会根据当前环境选择合适的工具。推荐安装 Typst（[官方安装说明](https://typst.app/open-source/#download)）并提供可用的中文字体，例如 Noto Serif CJK SC 和 Noto Sans CJK SC。Windows 样式模板优先使用宋体与微软雅黑，其他系统可按本机字体情况调整。

也可使用 Python 版 Typst 与 PDF 工具：

```bash
python -m pip install typst pypdfium2 pypdf pillow
```

如需处理图像型 PDF，可利用可用的 OCR 工具并人工核对关键公式及图表。若已具备 XeLaTeX 与 CTeX 环境，也可以采用该排版方案。依赖是否需要安装取决于 Codex 运行环境；Skill 本身不包含排版引擎或 OCR 模型。

## 目录结构

### Skill 仓库

```text
university-exam-review/
├── SKILL.md
├── README.md
├── agents/
│   └── openai.yaml
├── assets/
│   └── elegantbook-inspired.typ
├── references/
│   ├── material-analysis.md
│   ├── knowledge-explanation.md
│   ├── exercise-processing.md
│   ├── pdf-layout.md
│   ├── quality-check.md
│   └── resume.md
└── scripts/
    └── checkpoint.py
```

`SKILL.md` 定义执行流程，`references/` 包含各阶段详细规则，`assets/` 包含排版模板，`scripts/checkpoint.py` 提供断点校验与记录，`agents/openai.yaml` 提供显示名称和默认提示词。

### 每门课程的项目目录

在独立课程项目中运行 Skill，首次执行时会自动初始化以下目录。

```text
我的课程项目/
├── 课程PPT/      # 课程幻灯片、教师讲义
├── 考试范围/     # 教师指定范围、复习提纲、重点章节
├── 平时作业/     # 作业及对应参考答案
├── 参考试题/     # 历年试卷、模拟题、参考练习题
├── .review-work/ # 检查点、提取结果、排版源文件、验证报告及旧版 PDF
└── result/       # 仅保留最终期末复习精讲 PDF
```

每个输入目录可包含子目录。空目录表示暂无对应资料。考试范围为空时，默认根据 PPT 建立复习范围；课程教材不参与自动读取流程。

## 使用方法

1. 在 Codex 中打开某门课程的独立项目目录。
2. 调用 Skill 初始化工作目录，然后将课程 PPT、考试范围、作业与参考试题放入对应目录。
3. 直接调用 `$university-exam-review` 即可自动使用下方推荐提示词所定义的完整任务，也可按课程情况追加具体要求。
4. Codex 分批识别资料、构建知识体系、匹配习题、编写讲义和生成 PDF，并将中间产物及检查点写入 `.review-work/`。
5. 完成全部排版与内容检查后，在 `result/` 获取唯一的最终 PDF。

若任务中断，保持项目输入、`.review-work/` 及 `result/` 中的文件，重新调用 Skill 并说明“从上一次检查点继续，复用已有结果，直到生成并验证最终 PDF”。

### 推荐提示词（实测）

实际测试中，完整提示词的执行效果优于仅输入“生成复习资料”。该提示词已设为 Skill 的默认提示词，直接调用 `$university-exam-review` 即可执行完整任务。也可以复制以下原文使用。

```text
使用 $university-exam-review 整理当前项目的课程资料，空文件夹默认无对应资料，启用断点续传，按考试范围与PPT生成完整的ElegantBook风格期末复习精讲PDF，使用专业数学排版、收录参考试题原图（裁除答案与解析），完成知识点、题目、公式、目录和排版验证后保存至result文件夹，持续执行直至交付。最终result文件夹仅保留本次期末复习精讲PDF，检查点及中间产物保存在独立的.review-work文件夹。
```

### 查看恢复状态

在课程项目根目录执行以下命令，将 `SKILL_ROOT` 替换为实际 Skill 安装路径。

```text
python SKILL_ROOT/scripts/checkpoint.py status
python SKILL_ROOT/scripts/checkpoint.py check verify:pdf
```

检查点存储于 `.review-work/.review-progress/state.json`。状态校验用于确认输入和产物是否变化，实际知识点、习题及排版质量由 Skill 的验证流程检查。

## 实际测试

本 Skill 已在《信息论与编码》和《电磁场与微波》课程项目中进行测试，覆盖专业数学排版、参考试题截图、分阶段生成、全页渲染以及断点校验等流程。实际讲义内容与完整性取决于用户提供的课程资料及可用工具。

排版风格参考 [ElegantBook](https://github.com/ElegantLaTeX/ElegantBook)，模板使用 [Typst](https://github.com/typst/typst) 的原生数学模式。
