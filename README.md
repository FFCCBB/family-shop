# 家里购（family-shop）

家庭内部自用的轻量需求共享平台：谁想要啥丢进清单，谁方便谁认领去买，垫了钱自动记账。

这是一个练手 + 求职展示项目，从自己的技术积木整合而来，不是通用电商。

## 文档

- [技术设计](family-shop-design.md) — 范围、领域模型、状态机、架构、Agent 层、Phase 0-4 路线
- [开源调研与本地代码盘点](research-and-inventory.md) — GitHub 同类项目对比 + 可复用的自有 Python 代码清单

## 当前状态：Phase 0 完成

- [x] 四张表建成（Member / Wish / Expense / Settlement）
- [x] Wish 状态枚举 + 转换表定义
- [x] FastAPI 入口 + 健康检查接口 + Swagger 文档
- [x] 5 个冒烟测试全绿

**下一步：Phase 1** — WishService 状态机 + CRUD 路由 + 状态机测试

## 技术栈

Python 3.12 / FastAPI / SQLModel / SQLite / Jinja2 + HTMX（Phase 2）/ LangGraph（Phase 4）

## 本地开发

```bash
# 首次：创建虚拟环境并安装依赖
py -3.12 -m venv .venv
.venv/Scripts/python.exe -m pip install -r requirements.txt

# 启动服务
.venv/Scripts/uvicorn.exe app.main:app --reload

# 打开 Swagger 文档
# http://127.0.0.1:8000/docs

# 跑测试
.venv/Scripts/python.exe -m pytest tests/ -v

# 填充模拟数据（幂等，重复跑不会重复插入）
.venv/Scripts/python.exe -m app.seed
```

填充后打开 `/docs`，在「临时-数据观察」分类下可以点接口看数据：
- `/demo/overview` — 各表条数
- `/demo/wishes` — 需求清单（覆盖 5 种状态）
- `/demo/expenses` — 垫付记录

这套接口是练手期的观察窗口，Phase 1 正式 CRUD 上线后会删除。

默认只监听 `127.0.0.1`。家里人从手机访问才改成 `0.0.0.0`，且务必只在内网使用。

## 数据库

SQLite 文件在 `data/family_shop.db`（首次启动自动建）。备份时直接拷贝这个文件即可。
