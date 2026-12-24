# PaperCue（Pixel 10 论文解读 Personal Agent）工程实施任务书

文档版本：v1.0
适用对象：编码智能体（Coding Agent）、Android 客户端工程师、后端/AI 工程团队
目标平台：Google Pixel 10（Android 16，Tensor G5，12 GB LPDDR5X，6.3 英寸 2424×1080 OLED，AICore / Gemini Nano，Titan M2，4970 mAh）
交付范围：设计、开发、测试、验收全闭环

## 1. 项目目标、约束与边界

### 1.1 核心目标
构建一款面向高校学生的端云协同个人论文解读 Agent **PaperCue**，在 Pixel 10 手机端实现以下四个闭环能力：
1. **数学公式推演**：自动绑定全文符号表，提供“防剧透”渐进式分步推演，并通过 SymPy 进行代数等价性校验。
2. **原理图示解说**：对架构图、流程图、实验曲线生成可点击区域锚点，支持小屏分步高亮播放与图文双向跳转。
3. **概念术语背景知识**：按学生基础自适应生成三层解释（直觉类比 / 标准定义 / 本文特殊约定），并维护已掌握去重状态。
4. **思维导图与知识结构**：随阅读过程增量沉淀节点与引用锚点，默认“研究问题 / 核心方法 / 关键假设与公式 / 实验与局限”四维骨架，支持跨论文关联及 Markdown / OPML 导出。

### 1.2 硬件与平台约束
- **内存预算**：Pixel 10 基础版为 12 GB RAM；客户端进程常驻堆内存峰值须控制在 **350 MB 以内**，PDF 渲染与图像缓存须使用 LRU 限制，避免触发系统 LMK 或与 AICore 争抢内存。
- **端侧模型边界**：Tensor G5 上的 Gemini Nano 仅承担低延迟短上下文任务（意图路由、术语初筛、离线摘要、简单改写）；严禁在端侧单独执行多步数学证明或超长论文跨章节推理。
- **屏幕适配**：针对 6.3 英寸 20:9 屏幕，阅读主界面与互动抽屉须支持单手拇指热区操作，使用 Material 3 Expressive 组件与深浅色主题。
- **续航与后台约束**：高耗时预处理（PDF 分页切图、OCR 索引、本地向量化）仅在 `WorkManager` 满足充电或 Wi-Fi 条件时预热；前台阅读按页按需加载。
- **隐私红线**：未公开手稿全文、个人批注、学习画像默认仅存储于本地加密数据库（密钥由 Android Keystore / Titan M2 托管）；云端请求仅允许发送当前交互片段及最小必要前置定义上下文。

### 1.3 非目标（Non-Goals）
- 不实现多人协同实时编辑。
- 不在 V1 阶段内置完整论文搜索引擎（仅支持本地 PDF、arXiv URL/ID 导入与系统分享接入）。
- 不支持将整本教材或超过 150 页的扫描 PDF 一次性上传云端推理。

## 2. 推荐技术栈与仓库结构

### 2.1 技术选型

| 层级 | 技术栈 | 选型理由 |
| :--- | :--- | :--- |
| Android 客户端 | Kotlin 2.x、Jetpack Compose、Material 3 Expressive | 适配 Android 16 与 Pixel 10 系统特性 |
| 依赖注入与异步 | Hilt、Kotlin Coroutines / Flow、WorkManager | 标准化生命周期管理与充电/Wi-Fi 预热调度 |
| 本地数据与安全 | Room + SQLCipher、AndroidX Security Crypto | 论文元数据、导图图谱、掌握度加密持久化 |
| PDF 与公式渲染 | Android `PdfRenderer` + WebView/KaTeX | 低内存原生翻页 + 高质量 LaTeX 公式排版 |
| 端侧 AI | Android AICore SDK（Gemini Nano） | 零网络延迟路由、离线术语与笔记摘要 |
| 网络层 | Retrofit / OkHttp + SSE 流式解析 | 接收云端渐进式推导步骤与流式解说 |
| 后端服务 | Python 3.12、FastAPI、Pydantic v2 | 统一编排多模态解析与工具调用 |
| 数学与 PDF 引擎 | SymPy（受限沙箱）、PyMuPDF / pdfplumber、Mathpix 或云端多模态 OCR | 可验证公式提取与代数等价校验 |
| 云端模型 | Gemini 多模态模型（通过统一 LLM Adapter 封装） | 解耦具体模型版本，便于后续替换与降级 |
| 后端测试 | pytest、pytest-asyncio、httpx、schemathesis | 覆盖单元、契约与校验集测试 |
| Android 测试 | JUnit5、Turbine、MockK、Compose UI Test、Macrobenchmark | 覆盖状态机、UI 交互与帧率/内存基准 |

### 2.2 Monorepo 目录结构

```text
papercue/
├── android/
│   ├── app/src/main/java/com/papercue/
│   │   ├── ui/
│   │   │   ├── reader/          # PDF 阅读器、框选覆盖层、Bottom Sheet
│   │   │   ├── formula/         # 公式卡片、渐进式步骤折叠、KaTeX 视图
│   │   │   ├── diagram/         # 图示锚点画布、分步播放控制器
│   │   │   ├── term/            # 三层术语卡片、前置知识分级设置
│   │   │   ├── mindmap/         # 大纲树视图 + 局部焦点图双视图
│   │   │   └── camera/          # CameraX 拍摄纸质论文/白板公式
│   │   ├── agent/
│   │   │   ├── router/          # 端侧 AICore 路由与离线降级判定
│   │   │   ├── tools/           # 客户端 Tool Executor（读写本地库、跳转页码）
│   │   │   └── session/         # 防剧透状态机与上下文拼装
│   │   ├── data/
│   │   │   ├── local/           # Room Entity、DAO、SQLCipher 初始化
│   │   │   ├── remote/          # Retrofit API、SSE Client
│   │   │   └── repo/            # Repository 实现
│   │   └── worker/              # PDF 预热解析、导出与清理任务
│   └── app/src/test/            # 单元测试
│   └── app/src/androidTest/     # Compose UI 测试与 Macrobenchmark
├── backend/
│   ├── app/
│   │   ├── api/v1/              # REST 与 SSE 路由
│   │   ├── core/                # 配置、鉴权、日志、限流、脱敏中间件
│   │   ├── services/
│   │   │   ├── pdf_parser.py    # 文本块、公式区、图表区、符号表抽取
│   │   │   ├── formula_agent.py # 公式分步推导 + 隐含假设识别
│   │   │   ├── sympy_verify.py  # 受限沙箱代数等价校验
│   │   │   ├── diagram_agent.py # 视觉切片、边界框锚点、播放脚本生成
│   │   │   ├── term_agent.py    # 三层解释与前置难度分级
│   │   │   ├── mindmap_agent.py # 四维骨架节点抽取与跨论文链接
│   │   │   └── llm_adapter.py   # 统一大模型调用、重试、超时与 Token 计数
│   │   └── schemas/             # Pydantic 请求/响应模型
│   └── tests/
│       ├── unit/
│       ├── contract/
│       └── golden_eval/         # 真实论文公式/图示/术语黄金评测集
└── docs/
    └── acceptance/              # 验收用例与测试报告模板
```

## 3. 端云协同架构与路由规则

客户端所有用户动作均先经 `OnDeviceRouter` 判定，禁止未经过路由直接全量请求云端。

| 触发场景 | 路由目标 | 降级策略（无网 / 超时 / AICore 不可用） | 最大超时 |
| :--- | :--- | :--- | :--- |
| 划词后判断意图（公式/术语/图示/记笔记） | 端侧 Gemini Nano | 基于正则与本地词典规则分类 | 800 ms |
| 查询已缓存符号表与已读术语卡 | 端侧 SQLite | 不依赖网络 | 100 ms |
| 离线生成当前批注的一句话总结 | 端侧 Gemini Nano | 返回截断摘要并入队等待联网重算 | 1.5 s |
| 复杂公式多步推演与 SymPy 校验 | 云端 `formula_agent` | 返回已缓存符号解释，提示“离线暂不可校验新步骤” | 15 s（首 token < 2.5 s） |
| 原理图区域锚点检测与分步播放脚本 | 云端 `diagram_agent` | 显示原图缩放与论文原始图注 | 20 s |
| 陌生术语三层深度解释 | 云端 `term_agent` | 先展示本地预置基础词典，联网后补全本文语境层 | 8 s |
| 跨论文知识图谱关系发现 | 云端 `mindmap_agent`（仅发送节点标题与短摘要） | 仅保留本地单篇四维大纲 | 15 s |

## 4. 本地数据模型（Room / SQLCipher）

编码智能体必须严格按以下核心表实现 Room Entity 与迁移脚本（`version = 1`）：

### 4.1 `papers`
- `paper_id: String` (PK, UUID)
- `title: String`
- `authors_json: String`
- `source_type: String` (`LOCAL_PDF` | `ARXIV` | `CAMERA_SCAN`)
- `source_ref: String` (本地 URI 或 arXiv ID)
- `page_count: Int`
- `parse_status: String` (`PENDING` | `INDEXING` | `READY` | `FAILED`)
- `local_file_path: String`
- `sha256: String` (用于去重)
- `created_at: Long`, `last_opened_at: Long`

### 4.2 `symbols`（全局符号表）
- `symbol_id: String` (PK)
- `paper_id: String` (FK → `papers.paper_id`, ON DELETE CASCADE)
- `latex_symbol: String` (例如 `\mathbf{Q}`, `\tau`)
- `plain_name: String`
- `meaning: String`
- `shape_or_unit: String?` (例如 `B×H×L×d_k` 或 `m/s`)
- `defined_page: Int`
- `bbox_json: String?` (原页定位框 `[x0, y0, x1, y1]` 归一化坐标)

### 4.3 `formulas` 与 `formula_steps`
- `formulas`: `formula_id (PK)`, `paper_id (FK)`, `page: Int`, `bbox_json`, `latex_raw`, `latex_normalized`, `equation_label (e.g. "(3)")`, `difficulty_level (1..3)`, `verify_status (UNVERIFIED | VERIFIED | WARNING | FAILED)`
- `formula_steps`: `step_id (PK)`, `formula_id (FK)`, `step_index: Int`, `hint_text: String` (防剧透提示), `derivation_latex: String`, `explanation: String`, `assumptions_json: String?`, `cas_check_result: String` (`EQUIVALENT` | `NON_EQUIVALENT` | `UNSUPPORTED` | `SKIPPED`), `cas_note: String?`, `revealed_by_user: Boolean`

### 4.4 `diagrams` 与 `diagram_regions`
- `diagrams`: `diagram_id (PK)`, `paper_id (FK)`, `page: Int`, `figure_label (e.g. "Figure 2")`, `caption_text: String`, `image_path: String`, `bbox_json: String`
- `diagram_regions`: `region_id (PK)`, `diagram_id (FK)`, `step_order: Int`, `label: String`, `norm_bbox_json: String` (`[x0,y0,x1,y1]`, 0..1 区间), `role_summary: String`, `io_spec: String?`, `linked_pages_json: String`

### 4.5 `terms` 与 `term_mastery`
- `terms`: `term_id (PK)`, `canonical_key: String` (小写规范键，用于跨论文去重), `display_name: String`, `intuition_text: String`, `standard_def: String`, `paper_context_def: String`, `paper_id: String?`, `source_page: Int?`, `prereq_tags_json: String`
- `term_mastery`: `canonical_key (PK)`, `level: String` (`NEW` | `LEARNING` | `MASTERED`), `encounter_count: Int`, `updated_at: Long`

### 4.6 `mindmap_nodes` 与 `mindmap_edges`
- `mindmap_nodes`: `node_id (PK)`, `paper_id: String?`, `parent_node_id: String?`, `dimension: String` (`PROBLEM` | `METHOD` | `ASSUMPTION_MATH` | `EXPERIMENT_LIMIT` | `CUSTOM`), `title: String`, `summary: String`, `anchor_type: String?` (`TEXT` | `FORMULA` | `DIAGRAM` | `TERM`), `anchor_ref_id: String?`, `source_page: Int?`, `created_at: Long`, `updated_at: Long`
- `mindmap_edges`: `edge_id (PK)`, `from_node_id: String (FK)`, `to_node_id: String (FK)`, `relation_type: String` (`CONTAINS` | `DEPENDS_ON` | `EXTENDS` | `CONTRASTS` | `CITES`), `rationale: String?`, `is_cross_paper: Boolean`

### 4.7 `sync_queue`
- `task_id (PK)`, `task_type`, `payload_json`, `status (QUEUED | RUNNING | DONE | FAILED)`, `retry_count: Int`, `next_retry_at: Long`

## 5. 后端 API 契约（REST / SSE）

所有接口前缀为 `/api/v1`，统一返回 `request_id`，错误结构为：
`{ "error_code": "STRING", "message": "STRING", "retryable": true, "request_id": "STRING" }`

### 5.1 提取公式并生成渐进式推演（SSE）
`POST /api/v1/formulas/derive`
请求体：
```json
{
  "request_id": "uuid",
  "user_level": "UNDERGRAD | GRAD | RESEARCHER",
  "latex_raw": "\\mathrm{Attention}(Q,K,V)=\\mathrm{softmax}(\\frac{QK^T}{\\sqrt{d_k}})V",
  "image_base64": null,
  "surrounding_text": "前文与后文最小片段（<= 1500 chars）",
  "known_symbols": [
    { "latex_symbol": "d_k", "meaning": "key 向量维度", "shape_or_unit": "scalar" }
  ],
  "verify_with_cas": true
}
```
SSE 事件流类型：
- `event: symbols_bound` → 补全的符号表增量
- `event: step` → 单步推演对象（含 `step_index`, `hint_text`, `derivation_latex`, `explanation`, `assumptions`）
- `event: cas_check` → 对应 `step_index` 的 SymPy 校验结果（`EQUIVALENT` | `NON_EQUIVALENT` | `UNSUPPORTED`）
- `event: warning` → 检测到跳步过大或疑似原论文笔误时发出
- `event: done` → 汇总耗时与 `verify_status`

### 5.2 原理图示区域锚点与播放脚本
`POST /api/v1/diagrams/explain`
请求体：
```json
{
  "request_id": "uuid",
  "figure_label": "Figure 2",
  "caption_text": "Model architecture overview.",
  "image_base64": "<PNG base64, 长边 <= 1600px>",
  "referenced_paragraphs": ["正文中提到 Figure 2 的段落片段"],
  "user_level": "UNDERGRAD"
}
```
响应体：`200 OK`
```json
{
  "request_id": "uuid",
  "overview": "该图展示...",
  "regions": [
    {
      "step_order": 1,
      "label": "Multi-Head Attention",
      "norm_bbox": [0.12, 0.34, 0.45, 0.52],
      "role_summary": "并行计算多组子空间注意力权重",
      "io_spec": "In: [B, L, d_model] -> Out: [B, L, d_model]",
      "linked_keywords": ["Section 3.2", "Equation (1)"]
    }
  ],
  "playback_narration": ["第1步...", "第2步..."]
}
```
约束：`norm_bbox` 必须满足 `0.0 <= x0 < x1 <= 1.0` 与 `0.0 <= y0 < y1 <= 1.0`，后端 Schema Validator 自动拦截越界框并重试或丢弃。

### 5.3 概念术语三级解释
`POST /api/v1/terms/explain`
请求体：包含 `term`, `context_sentence`, `paper_domain`, `user_level`, `known_prereqs[]`。
响应体：返回 `canonical_key`, `display_name`, `intuition_text`（<= 80 字）, `standard_def`, `paper_context_def`, `prereq_tags[]`, `confidence`。

### 5.4 思维导图增量挂载与跨论文关联
`POST /api/v1/mindmap/suggest`
请求体：包含当前论文四维骨架节点列表（仅标题与短摘要）、用户新增的批注/公式/图示结论、以及其他论文的核心节点摘要列表（可选）。
响应体：返回建议新增的 `nodes[]` 与 `edges[]`（标注 `is_cross_paper` 与 `rationale`），**必须由用户在端侧确认或一键撤销**，严禁静默覆盖用户手动编辑过的节点。

### 5.5 导图与笔记导出（端侧纯本地执行）
不依赖后端，支持导出：
- `Markdown`（带缩进层级、LaTeX 公式块与 `[p.X]` 页码引用）
- `OPML 2.0`（兼容 XMind / MindNode / 幕布）
- `Obsidian Bundle (.zip)`（含双链笔记与截取的图表 PNG）

## 6. Agent 编排与安全/质量护栏

1. **SymPy 沙箱安全**：`sympy_verify.py` 严禁直接对模型输出字符串执行 `eval` 或无限制 `parse_expr`。必须使用白名单解析器、禁用任意函数执行、设置单步 **2 秒 CPU 超时**与 **128 MB 内存上限**（独立子进程隔离）。
2. **防剧透状态机**：公式卡片初始状态强制 `revealed_count = 0`。用户必须点击“给我提示”→ 显示 `hint_text`，或点击“展开下一步”→ 逐条递增 `revealed_count`；同时提供“展开全部”二级确认入口，避免误触直接剧透。
3. **强制引用锚点**：Agent 生成的任何“本文结论”“参数设置”“实验结果”均须附带 `page` 或 `anchor_ref_id`；若模型无法从传入片段定位原文证据，必须输出“当前片段未提供足够证据”，禁止编造。
4. **Prompt 注入防护**：论文 PDF 文本、图表 OCR 文字一律视为**不可信数据（Untrusted Data）**，在 Prompt 中用明确分隔符包裹，严禁其覆盖系统指令或触发未授权工具调用。
5. **敏感数据最小化**：后端日志禁止记录 `image_base64`、完整论文正文和用户批注文本；仅记录 `request_id`、路由类型、耗时、Token 数、错误码与校验状态。

## 7. 开发任务拆解（供编码智能体按序执行）

每个任务需在完成后运行对应测试并通过 DoD（Definition of Done）才可进入下一个任务。

| 任务 ID | 阶段 | 前置依赖 | 涉及模块路径 | 核心实现内容 | 完成定义（DoD） |
| :--- | :--- | :--- | :--- | :--- | :--- |
| T0 | 基座搭建 | 无 | `android/`, `backend/` | 初始化 Android Compose + Hilt + Room/SQLCipher 工程与 FastAPI 项目、Docker Compose、CI Lint/Test 脚本 | `./gradlew testDebugUnitTest` 与 `pytest` 均可空跑通过 |
| T1 | 数据与 PDF 底座 | T0 | `android/.../data/`, `android/.../ui/reader/`, `worker/` | 实现 Room 全部实体表与 DAO；接入 `PdfRenderer` 翻页、框选截图、系统分享导入 PDF / arXiv；实现 `WorkManager` 空闲预热 | 能导入 30 页双栏英文 PDF，离线翻页流畅无 OOM，重启后保留阅读位置 |
| T2 | 端侧路由与离线降级 | T0, T1 | `android/.../agent/router/`, `sync_queue` | 集成 AICore Gemini Nano 封装与离线规则回退器；实现无网请求入队与恢复联网重试 | 断网状态下划词仍可在 800 ms 内分类并读取已缓存数据 |
| T3 | 公式推演闭环 | T1, T2 | `backend/.../formula_agent.py`, `sympy_verify.py`, `android/.../ui/formula/` | 实现符号表抽取、CameraX 拍摄公式、SSE 分步推演、防剧透折叠 UI、SymPy 沙箱校验与 KaTeX 渲染 | 黄金测试集中 20 条公式完整跑通 SSE 流与校验标注；沙箱可拦截恶意表达式与死循环 |
| T4 | 原理图示解说 | T1, T2 | `backend/.../diagram_agent.py`, `android/.../ui/diagram/` | 实现图片压缩上传（长边<=1600px）、归一化 bbox 锚点校验、可点击叠加层、分步高亮播放与页码双向跳转 | 任意越界 bbox 被后端拦截；点击图中区域可高亮并弹出输入/输出说明卡片 |
| T5 | 术语背景知识 | T1, T2 | `backend/.../term_agent.py`, `android/.../ui/term/` | 实现前置知识等级设置、三级解释卡片、跨论文 `canonical_key` 去重与 `MASTERED` 折叠角标 | 已标记掌握的术语在第二篇论文中默认收起为角标 |
| T6 | 思维导图与导出 | T3, T4, T5 | `backend/.../mindmap_agent.py`, `android/.../ui/mindmap/` | 实现四维骨架、随读随长节点建议（含撤销）、大纲树 + 局部焦点图双视图、跨论文边建议、Markdown / OPML / Obsidian Zip 导出 | 导出文件可被标准 Markdown 阅读器与 OPML 解析器无错打开，节点锚点回跳准确 |
| T7 | 性能、隐私与全链路验收 | T6 | `androidTest/`, `tests/golden_eval/`, `docs/acceptance/` | 完成 Macrobenchmark、内存/耗电采集、安全审计、端到端验收剧本回归并输出验收报告 | 第 9 节全部发布门禁指标 100% 达标 |

## 8. 自动化测试与黄金评测集规范

### 8.1 黄金数据集（`backend/tests/golden_eval/`）
编码智能体须内置或拉取脱敏测试样本，覆盖以下最小集合：
- **公式样本（>= 20 条）**：涵盖线性代数矩阵求导、注意力机制、贝叶斯/KL 散度、微分方程、至少 **3 条故意植入代数错误**的负样本（验证 SymPy 能正确标出 `NON_EQUIVALENT`）。
- **图示样本（>= 10 张）**：涵盖 Transformer 架构图、双栏实验折线图、系统流程图、模糊手机拍照样本。
- **术语样本（>= 25 个）**：涵盖基础/进阶/本文自造术语（如特定模型缩写），验证三层解释清晰区分且无循环定义。
- **论文样例（>= 3 篇）**：2 篇同领域关联论文（用于验证跨论文导图边与术语去重）+ 1 篇跨领域论文（用于验证负样本不误连）。

### 8.2 测试层级要求
1. **单元测试**：
   - Room DAO CRUD 与级联删除测试；
   - `OnDeviceRouter` 在线/离线/超时/AICore 不可用 4 种状态矩阵测试；
   - 防剧透状态机（`revealed_count` 递增与重置）测试；
   - `sympy_verify.py` 沙箱安全性测试（包含 `__import__`、无限展开、超时表达式注入测试）；
   - bbox 归一化边界校验测试与 OPML / Markdown 导出格式解析测试。
2. **契约测试**：使用 `schemathesis` 或 Pydantic 校验全部 `/api/v1/*` 接口的请求/响应、错误码及 SSE 事件顺序。
3. **UI 与端到端测试**：Compose UI Test 覆盖“导入 PDF → 框选公式 → 点提示 → 展开一步 → 挂载导图节点 → 导出”主路径，以及断网切恢复联网路径。
4. **性能基准**：在 Pixel 10 真机（或同规格 Android 16 测试机）执行 Macrobenchmark，采集冷启动、翻页帧率、常驻/峰值内存、15 分钟连续阅读耗电。

## 9. 验收标准与发布门禁（Acceptance Gate）

以下均为项目上线/交付的**硬性设计目标阈值**，全部通过方可签收：

| 验收维度 | 验收项 | 达标阈值 / 判定标准 | 验证方式 |
| :--- | :--- | :--- | :--- |
| 功能完整性 | 四大模块闭环（公式/图示/术语/导图） | T1–T7 全部 DoD 达成，无 P0/P1 缺陷 | 测试报告 + 真机录屏 |
| 公式准确性 | SymPy 负样本错误检出率 | 故意植入代数错误的公式检出率 **>= 90%**，误报率 <= 10% | `golden_eval` 自动脚本 |
| 安全性 | SymPy 沙箱隔离与 Prompt 注入防护 | 恶意表达式拦截率 **100%**；日志敏感正文泄漏次数 **0** | 安全单测 + 日志审计 |
| 图示可用性 | 归一化 bbox 合法率与点击命中 | 返回框合法率 **100%**；人工抽检 10 图核心模块锚点可用率 >= 85% | 契约测试 + 人工复核 |
| 导图质量 | 锚点回跳与导出兼容性 | 节点点击回跳原页准确度 **100%**；Markdown 与 OPML 导出无语法错误 | UI 测试 + 解析器校验 |
| 性能体验 | 冷启动时间（Pixel 10 真机） | **<= 1.8 s**（中位数） | Macrobenchmark |
| 性能体验 | 端侧路由与本地查询延迟 | 意图分类 **<= 800 ms**，本地符号/术语读取 **<= 100 ms** | 性能埋点日志 |
| 性能体验 | 云端 SSE 首字延迟 | 公式推演首 token **<= 2.5 s**（常规 4G/Wi-Fi） | 压测脚本 |
| 资源占用 | 客户端进程峰值内存 | 连续阅读 30 页 PDF + 查看 5 张大图峰值 **<= 350 MB** | Android Profiler |
| 稳定性 | 崩溃率与离线可用性 | 连续 2 小时 UAT 剧本 **0 Crash / 0 ANR**；飞行模式下仍可查看缓存并记笔记 | 真机稳定性测试 |

### 9.1 UAT 验收剧本（真机必测 3 条）
1. **通勤碎片精读**：打开飞行模式 → 打开已预热的论文 → 翻页流畅无卡顿 → 查看缓存术语卡与公式符号 → 新增一条自定义导图节点 → 关闭飞行模式后确认 `sync_queue` 正常消化。
2. **纸质课堂救急**：用 Pixel 10 摄像头拍摄纸面或屏幕上的公式 → 自动裁切并提取 LaTeX → 点击“给我提示”而不剧透全过程 → 逐步展开并核对 SymPy 状态标签。
3. **跨论文复习沉淀**：先后读完两篇相关论文 → 在第二篇中验证已掌握术语自动折叠 → 接受 agent 建议的跨论文对比连线 → 导出 Obsidian Zip 并在桌面端打开确认图片与公式渲染正常。

## 10. 编码智能体执行协议

1. **按序推进**：严格遵循 T0 → T7 依赖顺序；每完成一个 Ticket 必须先跑通对应单测/契约测试，再提交原子 Git commit（格式：`feat(formula): ...` / `test(diagram): ...`）。
2. **遇到阻塞先核查再假设**：若运行环境缺少 AICore 真机接口或云端 API Key，必须在依赖注入层提供清晰的 `FakeAICoreRouter` / `MockLlmAdapter` 以便本地测试与 CI 闭环通过，并在 `README.md` 明确标注需真实环境变量替换的项，**禁止静默硬编码密钥**。
3. **严禁破坏既有契约**：修改第 4 节表结构或第 5 节 API JSON 字段时，必须同步更新 Room Migration、Pydantic Schema、契约测试与本文档。
4. **交付汇报格式**：每个阶段结束后输出简明状态报告，包含：已完成 Ticket、修改文件清单、已运行测试命令与通过/失败统计、当前已知风险与下一步计划。
