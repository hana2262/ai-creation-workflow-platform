# PROGRESS

## 当前日期

- 2026-04-24

## 当前阶段

- 当前正在从 Phase 2 向 Phase 3 过渡

## 已完成内容

### 基础工程与分层

- 已建立 Flask 项目骨架
- 已按 `api / service / repository / models / agents / providers / infra / utils` 分层
- 已完成基础日志、统一响应、基础鉴权工具
- 已补充 `.env` 自动加载与 `.env.example`

### 数据模型与数据库管理

- 已完成 SQLAlchemy 模型定义
- 已接入 Alembic
- 已移除启动时自动 `create_all()` 的临时建表方式
- 已完成以下表：
  - `users`
  - `projects`
  - `character_assets`
  - `templates`
  - `project_characters`

### 第一阶段接口

- 已完成 `auth` 基础接口：
  - register
  - login
- 已完成 `projects` CRUD
- 已完成 `characters` CRUD
- 已完成 `templates` 创建 / 列表 / 搜索
- 已完成 `project_characters`：
  - 绑定
  - 列表
  - 删除

### 测试与联调

- 已建立 pytest 测试结构
- 已完成第一阶段接口测试
- 已完成测试数据库独立配置
- 已通过本地联调和基础自动化测试

### 第二阶段 Prompt 生成前闭环

- 已完成 `POST /api/generation/prompt`
- 已完成 `PromptSpec` 中间语义稿
- 已完成以下第二阶段模块：
  - `LLMClient`
  - `PromptExtractor`
  - `PromptComposer`
  - `PromptRenderer`
  - `RuleEngineService`
  - `PromptGenerationService`
- 已完成规则层与 LLM 抽取层解耦
- 已完成标签型 / 自然语言型两类 Prompt 渲染路径
- 已完成基础规则注入：
  - 项目角色候选池
  - 显式选中角色优先
  - 模板筛选
  - 参考素材保留
  - Prompt 注入边界控制

### 第二阶段规则修正

- 已修正标签型平台优先使用 `platform_prompt_map_json[provider]`
- 已修正 `appearance_traits` 不再直接污染标签型最终 Prompt
- 已开始把外观 / 服饰 / 表情 / 风格 / 约束分槽
- 已修正标签型平台不再直接拼接中文人类描述
- 已补充 scene / style 中文到英文 tag 的最小映射
- 已做一轮人工验收，并根据实测结果补了规则补丁

## 当前进行中

- 准备进入 Phase 3
- 正在从“Prompt 生成前闭环”过渡到“真实任务执行闭环”
- 当前讨论重点是：
  - `generation_tasks`
  - `generated_assets`
  - 真实 Provider 提交链路
  - 任务状态更新机制

## 当前不做清单

- 暂不做多平台自动比选
- 暂不做复杂权限体系
- 暂不做自动记忆写入
- 暂不做异步任务队列
- 暂不做第三阶段之外的资产结果闭环扩展

## 下一步待办

1. 设计 `generation_tasks` 表
2. 设计 `generated_assets` 表
3. 确定 Provider 提交链路与适配边界
4. 确定任务状态更新机制
5. 完成第三阶段接口与服务编排

## 已知问题 / 技术债

- 规则映射目前仍有硬编码补丁
- scene / style 映射仍是规则表，不是可维护词典系统
- 平台词典尚未数据库化
- `provider_options` 目前只有预留结构，尚未细化
- 尚未接真实 Provider 提交
- 尚未建立任务状态机落库与结果归档闭环
- Phase 2 仍可能继续出现平台细节修正，但不应无限扩张

## 开发约束

后续开发必须遵守以下流程约束：

1. 后续每完成一个阶段或一个关键功能点，必须同步更新 `PROGRESS.md`
2. 后续每次代码功能变更后，必须补充 `CHANGELOG.md`
3. 阶段目标发生变化时，必须同步调整 `ROADMAP.md`
4. 不允许只改代码不更新进度文档
5. 后续开发要继续遵守主开发文档中的边界约束，不得随意跳阶段扩需求

## 当前项目判断

当前项目已经从“设计讨论阶段”进入“可持续迭代的工程开发阶段”。

Phase 1 和 Phase 2 已经建立了比较坚实的底座：

- 第一阶段完成了后端工程骨架、核心数据模型和基础接口
- 第二阶段完成了 Prompt 生成前闭环，并经过人工验收与规则补丁修正

现在最重要的判断是：不要在 Phase 2 上继续无边界打磨局部规则，而应该开始进入 Phase 3，建立真实任务执行与结果归档闭环。
