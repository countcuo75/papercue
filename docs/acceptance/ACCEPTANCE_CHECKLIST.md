# PaperCue 闭环验收清单（T0–T7）

## 自动化已通过项（CI / 沙箱）
- [x] T0：Monorepo 基座、FastAPI 接口契约、SymPy 安全隔离沙箱（6/6）
- [x] T1：`pypdf` 论文解析、SHA-256 去重、符号/图表/公式标签抽取、Room 11 表实体与 WorkManager 预热（9/9）
- [x] T2：离线意图路由矩阵、`SyncQueueManager` 指数退避队列、Android 单测文件
- [x] T3：20 条黄金公式评测集（负样本检出率 >= 90%，误报率 <= 10%）、`cos` 误拦 Bug 修复、`FormulaAgent` 预警与防剧透 UI 卡片（11/11）
- [x] T4：`DiagramAgent` 归一化 bbox 清洗过滤与 `DiagramExplainerScreen`
- [x] T5：`TermAgent` 三层解释、前置知识去重与 `TermContextCard`
- [x] T6：`MindmapAgent` 四维骨架、跨论文关键词连线（负样本不误连）、Markdown / OPML 2.0 导出与 Android 导出器

## 待真机/生产环境验收项（T7）
- [ ] Android Studio SDK 36 完整 Gradle 编译与 `testDebugUnitTest`
- [ ] 挂载真实 Gemini 多模态 API Key 与 SQLCipher Keystore 密钥（Titan M2）
- [ ] Pixel 10 真机 Macrobenchmark：冷启动 <= 1.8 s、常驻峰值内存 <= 350 MB
- [ ] 飞行模式通勤精读 / 摄像头拍公式 / 跨论文导图 Obsidian 导出 3 条 UAT 剧本
