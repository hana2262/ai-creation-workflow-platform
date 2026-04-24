# CHANGELOG

## 2026-04-23 Phase 1 变更记录

### 基础骨架建立

- 建立 Flask 项目骨架
- 建立 `api / service / repository / models / agents / providers / infra / utils` 分层
- 建立 `app.py`、`config.py`、`requirements.txt`、`README.md`
- 接入 SQLAlchemy、PostgreSQL、Redis 基础配置

### 核心数据模型与基础接口

- 新增 `users`
- 新增 `projects`
- 新增 `character_assets`
- 新增 `templates`
- 完成 `auth` 基础接口
- 完成 `projects` CRUD
- 完成 `characters` CRUD
- 完成 `templates` 创建 / 列表 / 搜索

### 数据库迁移管理

- 接入 Alembic
- 建立初始迁移目录结构
- 用迁移脚本替代启动时自动建表

### 项目与角色关联补充

- 新增 `project_characters`
- 完成项目与角色绑定 / 列表 / 删除接口
- 补齐对应 model / repository / service / api 分层实现

### 测试与联调

- 建立 `tests/` 目录
- 建立 pytest + Flask test client 基础测试结构
- 补充 auth / projects / characters / templates / project_characters 接口测试
- 完成基础联调与回归测试

## 2026-04-24 Phase 2 变更记录

### Prompt 生成前闭环主链路

- 新增 `api/generation_api.py`
- 新增 `agents/llm_client.py`
- 新增 `agents/prompt_extractor.py`
- 新增 `agents/prompt_composer.py`
- 新增 `agents/prompt_renderer.py`
- 新增 `service/rule_engine_service.py`
- 新增 `service/prompt_generation_service.py`
- 新增 `schemas/prompt_spec_schema.py`
- 新增 `utils/generation_validator.py`
- 新增 `/api/generation/prompt`

### PromptSpec 与规则层

- 建立 `PromptSpec` 作为中间语义稿
- 明确规则层与 Agent/LLM 的职责边界
- 实现角色候选池控制
- 实现显式选中角色优先
- 实现模板筛选与参考素材保留
- 实现标签型 / 自然语言型两类 Prompt 渲染路径

### 第二阶段测试

- 新增 `tests/test_generation_api.py`
- 新增 `tests/test_rule_engine.py`
- 新增 `tests/test_generation_llm_integration.py`
- 完成接口参数校验、错误路径、规则逻辑和真实 LLM 集成测试骨架

## 2026-04-24 Phase 2 修正规则记录

### 标签型平台注入修正

- 修正标签型平台不再直接注入中文 `appearance_traits`
- 标签型平台优先使用 `platform_prompt_map_json[provider]`
- 自然语言型平台继续允许更多依赖 `appearance_traits`

### PromptSpec 分槽修正

- 开始将外观 / 服饰 / 表情 / 风格 / 约束重新归位
- `appearance_fragments` 不再无差别堆积所有角色描述
- `constraints` 不再随意混入表情和风格性内容

### 标签型渲染器修正

- 标签型渲染器不再把中文 / 自然语言片段直接混进 `final_prompt`
- scene / style 中文描述在标签型平台下增加最小映射与清洗
- 对“希望画面偏……”这类用户意图表达增加最小清洗策略
- 已有英文 tag / 风格词继续保留并正常进入最终 Prompt

## 2026-04-24 文档与流程记录

### 项目文档同步

- 新增 `docs/ROADMAP.md`
- 新增 `docs/PROGRESS.md`
- 新增 `docs/CHANGELOG.md`
- README 增加开发路线图、进度和变更记录入口说明

### 配置与开发流程补充

- 接入 `.env` 自动加载
- 新增 `.env.example`
- 明确进度文档更新约束：
  - 完成阶段后更新 `PROGRESS.md`
  - 功能变更后更新 `CHANGELOG.md`
  - 阶段目标变化后更新 `ROADMAP.md`
