# 家里购 — 家庭内部需求共享平台技术设计

## 0. 一句话定位

一个家里人用的轻量工具：谁想要啥丢进清单，谁方便谁认领去买，垫了钱自动记账。
不是电商，是**信任环境下的需求协调器**。摩擦要低到"一句话说完就完事"。

---

## 1. 范围界定

### 做

| 能力 | 说明 |
|---|---|
| 需求清单 | 提出需求、填规格数量、改状态 |
| 认领 | 谁去买/带，一件需求只能一人认领 |
| 状态流转 | 想要 → 已认领 → 已买到 → 已结算 |
| 内部记账 | 谁垫了钱、谁欠谁、欠款汇总 |
| 自然语言入口 | "帮我记一下要买两箱无糖豆浆" 直接入库（Phase 4） |
| 采购汇总 | 按人/按状态汇总成一张单子 |

### 不做（至少第一版不做）

- 商品详情页、购物车、SKU、库存
- 真支付、退款、物流
- 注册登录的复杂流程（家庭内部用 PIN 或简单 token 就够）
- 推荐算法、营销
- 多租户

> 判断标准：如果一个功能只有淘宝需要、你家不需要，就不做。

---

## 2. 核心领域模型

四个实体，先建这四张表就够了：

```
Member   成员
  id, name, pin_hash, created_at

Wish     需求（核心）
  id, proposer_id, title, spec, qty, status, claimer_id, created_at, updated_at

Expense  垫付记录
  id, wish_id, payer_id, amount, note, created_at

Settlement 结算记录
  id, from_id, to_id, amount, note, created_at
```

### Wish 状态机（整个系统的骨架）

```
WANTED  ──认领──>  CLAIMED  ──买到──>  BOUGHT  ──结算──>  SETTLED
  │                   │
  └──取消──> CANCELLED <──取消──┘
```

规则：
- 只有 `WANTED` 能被认领，`CLAIMED` 只有认领人能改 `BOUGHT`
- `BOUGHT` 之后才能记 Expense
- 状态只能按箭头方向走，禁止跳跃（这条用代码里的转换表强制，别靠自觉）

---

## 3. 技术栈与理由

| 层 | 选型 | 理由 |
|---|---|---|
| 语言 | Python 3.11+ | 贴合你现在的 Agent 求职方向 |
| Web 框架 | FastAPI | 原生 async、Pydantic 校验、自带 Swagger，练手时调 API 极方便 |
| ORM / Schema | SQLModel | 把 SQLAlchemy + Pydantic 合一，代码量少一半，读起来干净 |
| 数据库 | SQLite | 零运维，单文件备份；将来要换 Postgres 只改连接串 |
| 配置 | pydantic-settings | 环境变量进 Pydantic，类型安全 |
| 模板 | Jinja2 + HTMX | 无构建步骤，页面局部刷新，比 Streamlit 更像产品 |
| Agent | LangGraph（Phase 4） | 把业务操作封装成 tool，刚好复用你实习里的 Agent 经验 |
| 测试 | pytest + httpx | FastAPI 官方推荐组合，写测试就是最好的"读代码"练习 |

依赖清单（`requirements.txt` 起步）：

```
fastapi>=0.110
uvicorn[standard]>=0.27
sqlmodel>=0.0.20
pydantic-settings>=2.0
jinja2>=3.1
python-multipart>=0.0.9
httpx>=0.27
pytest>=8.0
```

LangGraph 等到 Phase 4 再装，别一开始就把依赖搞复杂。

---

## 4. 架构分层

```
┌──────────────────────────────────────────┐
│  界面层   Jinja2 模板 + HTMX 局部刷新      │  ← Phase 2
├──────────────────────────────────────────┤
│  API 层   FastAPI routers / Pydantic      │  ← Phase 0-1
│           /wishes  /claims  /expenses     │
├──────────────────┬───────────────────────┤
│  Agent 层        │  业务服务层             │  ← Phase 4
│  LangGraph tools │  WishService           │
│  意图识别/路由    │  LedgerService         │
├──────────────────┴───────────────────────┤
│  数据层   SQLModel + SQLite                │
└──────────────────────────────────────────┘
```

**关键约束**：Agent 层只能调服务层，不能直接碰数据库。
这样你 Phase 0-1 写的纯 CRUD 代码，到 Phase 4 一行不用改就能被 Agent 复用。
这也是你实习里"MCP 工具框架"的同构设计——工具只是业务能力的另一层入口。

---

## 5. 目录结构（后续自己读代码时的地图）

```
family-shop/
├── pyproject.toml
├── requirements.txt
├── .env.example
├── README.md
├── app/
│   ├── main.py                 # FastAPI 入口、路由挂载
│   ├── config.py               # pydantic-settings 配置
│   ├── db.py                   # 引擎、Session、建表
│   ├── models.py               # SQLModel 四张表 + 状态枚举
│   ├── schemas.py              # API 出入参 Pydantic 模型
│   ├── services/
│   │   ├── wish_service.py     # 需求 CRUD + 状态机 ★核心
│   │   ├── ledger_service.py   # 垫付/欠款计算
│   │   └── member_service.py
│   ├── routers/
│   │   ├── wishes.py
│   │   ├── expenses.py
│   │   └── members.py
│   ├── agent/                  # Phase 4
│   │   ├── tools.py            # 把 service 包装成 LangGraph tool
│   │   ├── graph.py            # agent loop
│   │   └── prompts.py
│   ├── templates/              # Phase 2
│   │   ├── base.html
│   │   └── wishes.html
│   └── static/
│       └── app.js              # HTMX 场景下的少量脚本
└── tests/
    ├── test_wish_service.py    # 状态机测试 ★
    └── test_api_wishes.py
```

带 ★ 的两个文件是你最该精读的：状态机逻辑和它的测试。

---

## 6. Agent 层设计（求职亮点，Phase 4）

### 6.1 工具化

把服务层方法包装成 tool，Agent 只通过 tool 操作数据：

| Tool | 作用 | 对应服务 |
|---|---|---|
| `add_wish(title, spec, qty)` | 记一条需求 | `WishService.create` |
| `claim_wish(wish_id, member)` | 认领 | `WishService.claim` |
| `mark_bought(wish_id)` | 标记买到 | `WishService.mark_bought` |
| `record_expense(wish_id, amount, payer)` | 记账 | `LedgerService.add` |
| `summarize_wishes(filter)` | 汇总采购单 | `WishService.list` |

### 6.2 三层记忆（复用你实习经验）

- **短期**：对话上下文，记住"刚才说的两箱豆浆"
- **长期画像**：`Member.preference`，比如"妈常买无糖豆浆"，下次省略规格也能补
- **工具记忆**：上一次 tool 调用结果，用于多轮修正（"改成三箱"）

### 6.3 模型路由

- 意图明确、单步操作 → 小模型 / 本地模型（省钱、快）
- 汇总、多轮推理 → 大模型
- LLM 调用失败 → 降级到普通表单入口，不能让家里人用不了

### 6.4 为什么最后做

Agent 层依赖稳定的业务接口。先把 CRUD 写对、测试写全，再叠 Agent，
调试成本和失败率都会低一个量级。这也是工程上该有的顺序。

---

## 7. 渐进式实现路线（每个阶段都能跑）

### Phase 0 — 骨架（半天）
- 建项目、装依赖、四张表建起来
- `main.py` 跑通，打开 `/docs` 能看到 Swagger
- **练什么**：FastAPI 结构、SQLModel 关系映射
- **验收**：`uvicorn app.main:app --reload` 启动成功，`/docs` 可访问

### Phase 1 — 核心流程（1-2 天）
- `WishService` 全套 CRUD + 状态机转换表
- `wishes.py` 路由：增删改查、认领、标记买到
- `test_wish_service.py`：把非法状态跳转全测一遍
- **练什么**：状态机建模、事务边界、写测试
- **验收**：`pytest` 全绿；用 Swagger 手动走完一遍 想要→认领→买到

### Phase 2 — 界面（1 天）
- Jinja2 模板 + HTMX，一张清单页搞定
- 点击认领/标记买到局部刷新，不跳页
- **练什么**：前后端边界、模板继承、HTMX 心智模型
- **验收**：家里人不用看文档就能点明白

### Phase 3 — 记账（1 天）
- `Expense` 记录、`LedgerService` 算谁欠谁
- 一页欠款汇总："妈欠你 47 元"
- **练什么**：金额计算（用 `Decimal`，别用 float）、聚合查询
- **验收**：三笔垫付后欠款数字正确

### Phase 4 — Agent 层（2-3 天，简历重点）
- `tools.py` 包装服务层 → `graph.py` 跑 agent loop
- 自然语言入口 + 三层记忆 + 模型路由 + 降级
- **练什么**：tool design、prompt、模型路由、可观测性
- **验收**：在对话框输入"帮我记一下要买两箱无糖豆浆"，数据库里多一条记录

---

## 8. 关键取舍与风险

| 决策 | 理由 |
|---|---|
| 先 API 后界面 | Swagger 调试最快，界面最后做，避免边写界面边改接口 |
| 先 CRUD 后 Agent | Agent 是放大器，底层不对放大的是错误 |
| SQLite 不上 Postgres | 家庭规模太小，单文件备份反而更可靠 |
| 不做真支付 | 信任环境，记个数就够；接支付会把项目拖垮 |
| PIN 不做 OAuth | 内网用，够用即可；别裸奔到公网 |

风险：
- **别上公网**：家庭工具，绑 `127.0.0.1` 或内网地址，要外网访问再套 VPN
- **LLM 成本**：加缓存和降级，别让一句话记需求变成每次都调大模型
- **数据备份**：SQLite 文件定期复制一份就行，简单但要做

---

## 9. 下一步

设计先定在这里。要开工时从 Phase 0 开始，我可以帮你把骨架搭出来并写清楚注释，
然后你自己读、自己改——我配合做解释、debug 和重构建议。

真正该由你练的，是 Phase 1 的状态机和 Phase 4 的 Agent 层：
一个练工程基本功，一个直接对应你求职岗位。
