# 家里购 — 开源调研与本地代码盘点

> 生成时间：2026-12-07
> 用途：为"家庭内部需求共享 + 认领 + 记账"平台选型，并盘点可复用的自有 Python 代码。

---

## 一、GitHub 上的同类项目

### 1. ulsklyc/yuvomi — 最完整的"家庭管家"（强烈推荐先看）

- 地址：https://github.com/ulsklyc/yuvomi
- 规模：约 2.1k Star，4548 commits，持续高频更新
- 许可：MIT
- 技术栈：Node.js / SQLite，Docker 部署，256MB 内存起，PWA
- 与需求相关的模块：
  - **Shopping**：共享购物清单，按货架分区
  - **Tasks**：看板、截止日期、多人指派 —— 对应"认领"的成熟实现
  - **Budget**：收入支出、共同开销分摊、**债务简化（debt simplification）** —— 对应"内部记账"且算法已做好
  - **Family**：成员档案、角色、邀请链接
  - **Rewards**：积分 + 兑换目录（你之前的 quest-board 也做过类似的）
- 模块间联动：菜谱 → 购物清单、勾选 → 入库、完成任务 → 发积分
- 关键价值：**你的设计里最难的两块（状态流转 + 债务简化），它都有现成实现可参考**
- 局限：Node.js 技术栈，不是 Python；20 个模块对你家用太重
- 用法：**不改它、fork 它，而是读它的 Shopping/Tasks/Budget 模块设计**，把你设计文档里的状态机和账本算法补齐

### 2. KitchenOwl — 购物清单 + 分摊（Python/Flask 参考）

- 约 3.8k Star，AGPL-3.0，Python + Flask + Flutter
- 自托管、共享家庭、实时购物清单、菜谱、用餐计划、**成员间费用分摊**
- 价值：Python 后端实现，架构比 yuvomi 轻，适合参考"购物清单 + 记账"如何放在一个 Python 服务里

### 3. Abuarchiv/manawg — 合租室友应用（最贴近"认领+分摊+清单"）

- 地址：https://github.com/Abuarchiv/manawg
- 许可：Apache-2.0，Docker Compose 自托管，PWA
- 功能：账单分摊、打扫轮值、**共享购物清单**、日历、留言板、群聊
- 工程细节值得抄：
  - **金额全部按整数分存储**，分摊结果能加回总额（正好对应你设计里的 Decimal 要求）
  - 离线操作排队，恢复后不重复提交（幂等设计）
- 价值：这是和你需求最接近的一个，建议重点看它的数据模型

### 4. spliit-app/spliit — 纯费用分摊（MIT）

- 约 3.1k Star，Next.js + Prisma，可自托管
- 只做分摊：群组余额、不等额拆分、报销条目、小票扫描
- 价值：如果你只想要"谁欠谁"这一块，这是最专注的参考

### 5. AnvithShetty10/expense-share — FastAPI + 分摊（技术栈完全对齐）

- Python 3.11 + FastAPI + SQLAlchemy 2.0 async + PostgreSQL + Redis
- 支持 equal / percentage / manual 三种拆分，自动算谁欠谁
- 价值：**和你选的 Python+FastAPI 技术栈完全一致**，JWT、pytest、Docker Compose 的工程结构可直接借鉴

### 选型结论

| 需求块 | 参考项目 | 抄什么 |
|---|---|---|
| 购物清单 + 认领状态 | yuvomi (Tasks/Shopping)、manawg | 状态字段设计、多人指派 |
| 内部记账 + 债务简化 | yuvomi (Budget)、manawg、spliit | 整数分存储、债务简化算法 |
| FastAPI 工程结构 | expense-share | 分层、JWT、pytest、Docker |
| Agent 层 | 无需外部项目，用你自己的 agent_fw | 模型路由 + tool 调用 |

**不要直接部署任何一个来当"自家电商"**：它们要么太重（yuvomi 20 模块），要么缺认领环节。
正确用法是：拿它们的设计做参照，写你自己的轻量版，这样才达到练手目的。

---

## 二、本地 Python 代码盘点

按修改时间排序（最近在前）：

### A 组 — 直接可复用（FastAPI + SQLite 家族，强烈建议整合）

| 文件 | 修改时间 | 内容 | 可复用点 |
|---|---|---|---|
| `fitness-tracker/app.py` | 2026-10-28 | 训练记录 App，FastAPI + SQLite + 本地 Ollama，292 行 | **整套骨架**：FastAPI 入口、局域网 IP 打印、PWA 图标生成、静态挂载、AI 缓存 |
| `fitness-tracker/db.py` | 2026-10-28 | sqlite3 数据访问层，零外部依赖 | 每次调用新建连接、init_db 幂等建表、`row_factory` 的用法 |
| `fitness-tracker/ai.py` | 2026-10-27 | Ollama 调用（urllib），多模态识别 + 文字分析 | **Phase 4 的 LLM 调用层**：本地模型、prompt 模板、JSON 输出解析 |
| `fitness-tracker/seed_from_sunology.py` | 2026-10-27 | 数据导入脚本 | 造测试数据的套路 |
| `WorkBuddy/2026-11-29-11-33-40/quest-board/app.py` | 2026-11-30 | 任务积分系统，FastAPI + SQLite + OpenAI 兼容 API 评分，417 行 | **Wish 状态机 + 积分商城的现成参考**（有 shop_items 表），AI 评分调用 |
| `PycharmProjects/agent_fw/main.py` | 2026-12-03 | LangChain 模型路由（search/chat/scene/unsupported）+ tool 定义 | **Phase 4 Agent 层直接搬**：`plan_request` 用 `with_structured_output` 做意图路由 |
| `PycharmProjects/agent_fw/scene_engine.py` | 2026-12-03 | 场景规则引擎 | 条件规则触发，可改造成"到货提醒" |

### B 组 — 算法/练习，不建议整合

| 文件 | 修改时间 | 内容 |
|---|---|---|
| `pythonWork/gradient_check.py` | 2026-12-07 | 梯度检查 |
| `pythonWork/linear_step.py` | 2026-12-07 | 线性步长 |
| `pythonWork/calc.py` | 2026-12-06 | 计算脚本 |
| `WorkBuddy/2026-12-05-12-22-50/sliding_window_demo.py` | 2026-12-05 | 滑动窗口 |
| `WorkBuddy/2026-12-05-12-22-50/min_window_demo.py` | 2026-12-05 | 最小窗口 |
| `leetcode/phase1/*.py` | 2026-10-20 | LeetCode 21/371/912 |

### C 组 — 工具脚本，与电商平台无关

| 目录 | 内容 |
|---|---|
| `wx_tools/*.py` | 微信聊天记录解密导出 |
| `WorkBuddy/2026-11-29-11-33-40/scan_pdfs.py`、`inspect_kw.py` | PDF 扫描、关键词检查 |
| `Documents/Codex/**/*.py` | 简历/报告生成脚本 |

---

## 三、整合建议（对应设计文档的 Phase）

```
Phase 0 骨架     ← 复制 fitness-tracker 的 app.py + db.py 结构
Phase 1 状态机   ← 参考 quest-board/app.py 的任务状态字段，按设计文档的状态机重写
Phase 2 界面     ← 复制 fitness-tracker/static 的 PWA 套路
Phase 3 记账     ← 抄 manawg 的整数分存储 + yuvomi 的债务简化思路
Phase 4 Agent    ← 直接搬 agent_fw/main.py 的 plan_request + tool 定义，
                    把 ai.py 的 Ollama 调用层接进来
```

**一句话**：你过去两个月写的东西，恰好凑齐了这个项目的全部技术积木 ——
FastAPI 骨架、SQLite 访问、AI 本地调用、Agent 意图路由，都现成。
整合的重点不是从零写，而是把它们按设计文档的分层重新组织。

---

## 四、注意

- 本地代码扫描为**只读盘点**，没有移动、修改或删除任何源文件。
- `fitness-tracker` 和 `quest-board` 里有真实个人数据（训练记录、任务），整合时只搬代码结构，不搬 `data/`。
