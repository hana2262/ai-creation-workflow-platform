# AI创作资产管理与生成工作流平台

基于 Flask + SQLAlchemy + PostgreSQL 的第一阶段后端基础实现，当前覆盖用户认证、项目、角色资产、项目角色关联、模板管理，并预留 Redis、Agent、Provider 扩展入口。

## 技术栈

- Python 3.11+
- Flask
- SQLAlchemy
- Alembic
- PostgreSQL
- Redis（本阶段仅完成接入预留）

## 目录结构

```text
.
├── app.py
├── config.py
├── requirements.txt
├── README.md
├── alembic.ini
├── alembic/
├── api/
├── service/
├── repository/
├── models/
├── agents/
├── providers/
├── infra/
└── utils/
```

## 环境变量

项目启动时会自动加载项目根目录下的 `.env` 文件，因此本地开发优先推荐使用 `.env`，不需要把配置写进系统环境变量。

| 变量名 | 默认值 | 说明 |
| --- | --- | --- |
| `DATABASE_URL` | `postgresql+psycopg2://postgres:postgres@localhost:5432/ai_creation` | PostgreSQL 连接串 |
| `REDIS_URL` | `redis://localhost:6379/0` | Redis 连接串 |
| `SECRET_KEY` | `change-me-in-production` | Token 签名密钥 |
| `AUTH_TOKEN_EXPIRES_IN` | `86400` | 登录 token 过期秒数 |
| `APP_HOST` | `127.0.0.1` | Flask 监听地址 |
| `APP_PORT` | `5000` | Flask 监听端口 |
| `FLASK_DEBUG` | `false` | 是否开启调试 |
| `LLM_PROVIDER` | `openai_compatible` | 当前 LLM 接入类型 |
| `LLM_API_BASE_URL` | `https://api.openai.com/v1` | LLM API 基础地址 |
| `LLM_API_KEY` | 空 | LLM API Key |
| `LLM_MODEL` | 空 | LLM 模型名 |
| `LLM_TIMEOUT_SECONDS` | `30` | LLM 请求超时时间 |

## 数据库初始化与迁移

首次安装依赖后，先执行迁移初始化数据库结构：

```bash
pip install -r requirements.txt
alembic upgrade head
```

后续模型变更统一通过 Alembic 管理：

```bash
alembic revision --autogenerate -m "describe change"
alembic upgrade head
```

回滚一版迁移：

```bash
alembic downgrade -1
```

## 本地启动

1. 创建并激活虚拟环境。
2. 安装依赖：`pip install -r requirements.txt`
3. 复制 `.env.example` 为 `.env` 并填写本地配置
4. 准备 PostgreSQL 和 Redis
5. 执行迁移：`alembic upgrade head`
6. 启动服务：`python app.py`

应用启动时不再自动建表，数据库结构完全由 Alembic 管理。

`.env` 示例：

```env
DATABASE_URL=postgresql+psycopg2://postgres:postgres@localhost:5432/ai_creation
REDIS_URL=redis://localhost:6379/0
SECRET_KEY=change-me-in-production
APP_HOST=127.0.0.1
APP_PORT=5000
FLASK_DEBUG=false
LLM_PROVIDER=openai_compatible
LLM_API_BASE_URL=https://api.openai.com/v1
LLM_API_KEY=
LLM_MODEL=
LLM_TIMEOUT_SECONDS=30
```

## 接口列表

### Auth

- `POST /api/auth/register`
- `POST /api/auth/login`

### Projects

- `POST /api/projects`
- `GET /api/projects`
- `GET /api/projects/<id>`
- `PUT /api/projects/<id>`
- `DELETE /api/projects/<id>`
- `POST /api/projects/<id>/characters`
- `GET /api/projects/<id>/characters`
- `DELETE /api/projects/<id>/characters/<relation_id>`

### Characters

- `POST /api/characters`
- `GET /api/characters`
- `GET /api/characters/<id>`
- `PUT /api/characters/<id>`
- `DELETE /api/characters/<id>`

### Templates

- `GET /api/templates`
- `POST /api/templates`
- `GET /api/templates/search`

### Generation

- `POST /api/generation/prompt`

## 认证方式

- 注册、登录成功后返回 `access_token`
- 受保护接口通过请求头传入：`Authorization: Bearer <access_token>`

## 当前数据表

- `users`
- `projects`
- `character_assets`
- `project_characters`
- `templates`

## 开发说明

- API 层只负责路由、参数接收、统一响应
- Service 层负责业务逻辑
- Repository 层负责数据库 CRUD
- 第二阶段已实现生成前闭环：规则筛选、语义抽取、PromptSpec 组装和平台草案渲染
- 当前仍未实现 Provider 提交、任务状态机、生成结果落库

## 第二阶段 LLM 配置

当前 `LLMClient` 使用 `openai_compatible` 接入方式，读取以下配置：

```bash
LLM_PROVIDER=openai_compatible
LLM_API_BASE_URL=https://api.openai.com/v1
LLM_API_KEY=your_api_key
LLM_MODEL=gpt-4.1-mini
LLM_TIMEOUT_SECONDS=30
```

配置完成后，可通过 `POST /api/generation/prompt` 生成结构化 `PromptSpec` 和可预览 `final_prompt`。

## 测试

运行全部测试：

```bash
python -m pytest -q
```

真实 LLM 集成测试文件为 `tests/test_generation_llm_integration.py`。当 `LLM_API_KEY` 和 `LLM_MODEL` 未配置时会自动跳过。

## 项目文档

- `docs/ROADMAP.md`：长期路线图与阶段规划
- `docs/PROGRESS.md`：当前开发进度与下一步重点
- `docs/CHANGELOG.md`：阶段性功能变更记录
