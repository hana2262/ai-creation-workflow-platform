# AI创作资产管理与生成工作流平台开发文档

## 1. 项目定位

### 1.1 项目名称
AI 创作资产管理与生成工作流平台

### 1.2 一句话简介
面向 AI 漫画/插画创作的项目级工作台，围绕平台选择、分镜脚本、角色资产、Prompt 装配、生成任务与结果归档构建完整闭环，并通过 Agent 提供项目级协同。

### 1.3 项目目标
构建一个以 Flask 为核心后端、具备 Redis 缓存能力、支持多 Provider 适配、具备 Agent 协作能力的 AI 创作系统，用于管理创作项目、角色资产、通用模板、生成任务和生成结果。

### 1.4 项目价值
本项目不是单纯的“生图调用器”，而是一个面向创作工作流的系统，主要价值在于：

1. 把平台选择、分镜、角色资产、Prompt 生成、任务提交、结果归档串成完整闭环
2. 让 Agent 基于整个项目上下文提供定制化协助，而不是只做单轮 Prompt 改写
3. 通过角色资产与通用模板复用，减少创作过程中的重复劳动
4. 用统一 Provider 适配层屏蔽不同平台的参数差异

---

## 2. 产品完成形态

### 2.1 完整产品形态定义
一个面向 AI 漫画/插画创作的项目级工作台。

用户围绕“项目”组织创作目标、角色资产、分镜脚本、Prompt、生成任务与结果资产。系统允许用户在任务级别选择不同平台完成生成，并通过 Agent 在项目级上下文中提供脚本整理、Prompt 装配、参数补全与创作建议。

### 2.2 Agent 在产品中的生态位
Agent 不是一个单纯聊天机器人，而是“项目级创作协同 Agent”。

其核心作用包括：

1. 全局上下文理解：理解项目设定、角色资产、历史任务与用户习惯
2. 创作协助：帮助整理分镜脚本、生成 Prompt 草案、按平台改写 Prompt
3. 参数补全：发现缺失信息、冲突设定时主动提示用户补充
4. 复用建议：基于已有角色资产、模板和历史案例辅助生成

### 2.3 用户创作主链路
基于真实创作习惯，系统主链路定义为：

平台选择 → 创建创作任务 → 写/整理分镜脚本 → 注入角色/固定提示词资产 → Agent 按平台生成 Prompt 草案 → 用户微调 → 提交生成 → 回收结果并归档资产

### 2.4 设计原则

1. 用户主控：平台由用户主选，Agent 辅助建议，不自动替用户决定
2. 链路可微调：平台、PromptSpec、最终参数均允许用户手动修改
3. 任务级平台选择：一个项目内可以使用多个不同 Provider
4. 资产复用优先：角色、服饰、动作、表情等尽可能沉淀成可复用组件

---

## 3. MVP 范围

### 3.1 MVP 目标
第一期只做一条清晰、可演示、可落地的创作闭环：

选平台 → 创建任务 → 写分镜 → 注入角色资产与通用模板 → Agent 生成 Prompt 草案 → 用户微调 → 提交生成任务 → 查询状态 → 保存结果为资产

### 3.2 MVP 验收标准

1. 能注册/登录
2. 能创建项目并进入工作台
3. 能管理角色资产与通用模板
4. 能选平台并生成/微调 Prompt
5. 能成功提交至少 2 个 Provider 的生成任务
6. 能查看任务状态、回收结果并归档为资产
7. 有 README、接口说明、基础日志

### 3.3 MVP 不做清单

#### 明确不做
1. 多平台自动比选
2. 复杂权限体系
3. 自动记忆写入
4. 时间轴式编辑器

#### 可做但降级实现
1. 长篇小说改编：支持上传/粘贴，由 Agent 分块整理 + 分章节生成分镜，不做全自动成片

### 3.4 第一阶段建议支持的 Provider

1. 本地 Provider：Stable Diffusion
2. 远程 Provider：NovelAI
3. 远程 Provider：GPT Image 或 Nano Banana 二选一

优先保证“1 本地 + 2 远程”的能力覆盖。

---

## 4. 技术选型

### 4.1 最终拍板技术栈

- 前端：Vue 3
- 网关：Nginx
- 后端：Python + Flask
- ORM：SQLAlchemy
- 数据库：PostgreSQL
- 缓存：Redis
- Agent：LangGraph
- 文件存储：本地目录起步，后续可切 MinIO
- 多平台接入：Provider Adapter 模式

### 4.2 选型说明

#### Flask
使用 Flask 作为轻量级后端框架，便于体现 api/service/repository 分层与工程规范。

#### PostgreSQL
适合作为主数据库，承载项目、角色资产、任务、生成结果等结构化数据。

#### Redis
用于缓存、任务状态短缓存、限流、防重复提交与幂等等场景。

#### LangGraph
用于构建 Agent 工作流，但第一期必须控制节点数量，避免图过大导致架构臃肿。

#### Adapter 模式
为各个平台包一层统一接口，使业务层不直接耦合各平台参数细节。

---

## 5. 系统分层架构

系统按以下 6 层设计：

1. 前端层：管理台 / 创作工作台
2. 网关层：Nginx，做反向代理、静态资源和基础限流
3. API 层：Flask 路由，请求校验、统一响应
4. 业务层：Service，负责项目/资产/任务/生成流程
5. Agent 层：脚本生成、Prompt 编排、工作流决策
6. 数据层：PostgreSQL + Redis + 外部 AI 平台

补充分层：

- Repository 层：数据库 CRUD 与查询封装
- 基础设施层：Redis、日志、配置、文件存储、第三方平台 Client

---

## 6. 后端目录结构建议

```text
project-root/
│
├─ app.py
├─ config.py
├─ requirements.txt
├─ README.md
│
├─ api/
│  ├─ __init__.py
│  ├─ auth_api.py
│  ├─ project_api.py
│  ├─ character_api.py
│  ├─ template_api.py
│  ├─ generation_api.py
│  └─ task_api.py
│
├─ service/
│  ├─ __init__.py
│  ├─ auth_service.py
│  ├─ project_service.py
│  ├─ character_service.py
│  ├─ template_service.py
│  ├─ prompt_service.py
│  └─ task_service.py
│
├─ repository/
│  ├─ __init__.py
│  ├─ user_repository.py
│  ├─ project_repository.py
│  ├─ character_repository.py
│  ├─ template_repository.py
│  ├─ task_repository.py
│  └─ asset_repository.py
│
├─ models/
│  ├─ __init__.py
│  ├─ user.py
│  ├─ project.py
│  ├─ character_asset.py
│  ├─ template.py
│  ├─ generation_task.py
│  └─ generated_asset.py
│
├─ agents/
│  ├─ __init__.py
│  ├─ graph.py
│  ├─ nodes/
│  ├─ prompt_agent.py
│  └─ script_agent.py
│
├─ providers/
│  ├─ __init__.py
│  ├─ base.py
│  ├─ stable_diffusion_adapter.py
│  ├─ novelai_adapter.py
│  └─ gpt_image_adapter.py
│
├─ infra/
│  ├─ __init__.py
│  ├─ redis_client.py
│  ├─ storage.py
│  ├─ logger.py
│  └─ settings.py
│
└─ utils/
   ├─ __init__.py
   ├─ response.py
   ├─ validator.py
   └─ security.py
```

---

## 7. 数据模型设计

### 7.1 users
MVP 先做极简用户表。

字段：
- id
- username（唯一）
- password_hash
- created_at
- updated_at

说明：
- 不存明文密码
- 第一版不做邮箱、手机号、头像、第三方登录、角色权限

### 7.2 projects
项目是创作容器，不直接存资产。

字段：
- id
- user_id
- name
- description
- target_platform（可选，表示默认偏好）
- content_type（漫画 / 单图 / 插画）
- status
- created_at
- updated_at

说明：
- 项目只记录创作上下文
- 具体任务在任务级别决定 Provider

### 7.3 character_assets
角色资产用于沉淀可直接参与生图的角色信息。

字段建议：
- id
- user_id
- name
- appearance_traits
- platform_prompt_map_json
- created_at
- updated_at

说明：
- 角色主档只保留与生图直接相关的信息
- 性格、禁忌等不进入第一期提示词资产核心字段
- 平台提示词配置可按 NovelAI / SD / GPT Image 分平台维护

### 7.4 project_characters（建议补充）
用于项目与角色的弱关联。

字段建议：
- id
- project_id
- character_id
- alias（可选）
- created_at

说明：
- 角色资产本身归用户所有、可跨项目复用
- 项目通过关联表挂多个角色

### 7.5 templates
通用模板表，用于服饰、动作、表情等公共组件。

字段：
- id
- type（outfit / expression / action）
- name
- gender_scope
- prompt_fragment
- thumbnail_url
- platform_scope
- tags
- created_at

说明：
- 模板是公共素材，不直接绑定单个角色
- 角色只挂专属项，通用模板大家共用
- 使用方式为“中文搜索优先 + 分类筛选兜底”

### 7.6 generation_tasks
表示一次真实的生成请求，是过程记录。

字段：
- id
- project_id
- user_id
- provider
- task_type
- input_prompt
- input_params_json
- status
- error_message
- created_at
- updated_at

说明：
- task 记录的是一次执行过程
- 一个项目可以有很多 task
- 一个 task 对应一个平台、一次参数组合

### 7.7 generated_assets
表示某次任务产出的结果，是最终资产。

字段：
- id
- task_id
- project_id
- asset_type
- file_url
- thumbnail_url
- meta_json
- created_at

说明：
- 一个 task 可以产出多个 asset
- task 是过程，asset 是结果

---

## 8. 文件存储策略

### 8.1 第一阶段方案
第一期先使用本地目录作为文件存储。

### 8.2 后续扩展
后续可切换到 MinIO 作为对象存储。

### 8.3 资产管理模式
定义三种资产模式：

1. 引用模式
   - 平台只记录路径/元数据
   - 不删除用户本地源文件

2. 托管模式
   - 文件进入平台工作目录
   - 平台可管理、可删除

3. 平台产物
   - 平台生成并归档的图/视频
   - 默认视为平台可管理资产

### 8.4 设计结论
第一期采用“引用模式 / 托管模式”分离。

规则：
- 引用资产：平台只管理记录，不删本地源文件
- 托管资产：进入平台工作目录后，平台可管理、可删除
- 平台产物：平台生成的图/视频，默认视为可管理资产

---

## 9. Provider 适配层设计

### 9.1 总体原则
不要先做“统一平台”，而先做“统一任务语义”。

系统内先定义：
1. Intent：用户想做什么
2. PromptSpec：中间语义表示
3. ProviderAdapter：各平台翻译器

平台差异放在 Adapter 内部解决，不放在业务层解决。

### 9.2 Provider 分类

1. 本地 HTTP Provider
   - Stable Diffusion
   - 常见启动器适配，如秋叶启动器

2. 远程 API Provider
   - NovelAI
   - GPT Image / Nano Banana
   - 国内模型平台 API

### 9.3 Adapter 统一接口
每个 Provider Adapter 至少实现：

- build_payload()
- submit_task()
- query_status()
- normalize_result()

### 9.4 Prompt 适配策略
不要按平台直接区分 Prompt，而是采用“两层模型”：

#### 通用层
保留共性字段：
- prompt
- negative
- size
- steps
- seed
- refs

#### 平台扩展层
存放差异化参数：
- provider_options

### 9.5 Prompt 构建理念
不要使用“整模板”思路，而是 Prompt 组件装配。

按槽位拆：
- 人物
- 服饰
- 动作
- 神态
- 场景
- 镜头
- 风格

模板是结构，文档是素材库。

### 9.6 平台选择策略
平台选择放在任务级，不放在项目级。

项目只记录：
- 常用平台
- 平台偏好

真正提交时，每个分镜/任务都可选不同 Provider。

### 9.7 路由原则
用户主选，Agent 辅选，不做自动替用户决定。

---

## 10. Agent 设计

### 10.1 Agent 核心定位
Agent 是项目级创作协同助手，不是黑盒式自动创作器。

### 10.2 Agent 核心能力

1. 为文生图/视频提供提示词生成功能
2. 润色用户提供的提示词，按平台调整内容与格式
3. 协助整理分镜脚本
4. 参考历史资产和角色设定进行参数装配
5. 发现缺失信息并追问用户

### 10.3 第一阶段暂不做或弱化的 Agent 能力

1. 不做多平台自动比选
2. 不做高要求的参考图/历史资产分析
3. 不做高度自动化的长篇小说全自动改编

### 10.4 长篇创作能力边界
如果用户上传长篇小说或大段设定：
- Agent 可做分块阅读
- 可做章节整理
- 可生成分镜草案
- 不做“一键全自动改编成片”

### 10.5 Agent 链路
用户语义 → Agent 判断任务类型 → 选平台/模式 → 生成对应 PromptSpec → Adapter 翻译参数 → 调 API

### 10.6 用户微调原则
链路中途允许用户手动微调：
- 平台可改
- Agent 生成的 PromptSpec 可改
- 最终 Provider 参数也可改

---

## 11. 任务状态机设计

### 11.1 第一阶段状态机
- draft
- pending
- running
- success
- failed
- cancelled（可选）

### 11.2 状态含义
- draft：参数已填，未提交
- pending：已入队待执行
- running：平台/API 处理中
- success：产物已落盘并入库
- failed：执行失败，有错误信息
- cancelled：用户主动取消

### 11.3 关键约定

1. 任务终态不回退
2. success/failed/cancelled 后不再回到 running
3. 失败后保留原参数和错误信息，由用户手动修改或重试
4. 不自动生成新 draft，不自动替用户优化参数

### 11.4 任务记录与草稿关系
- 任务记录：一次真实执行，终态后结束
- 编辑表单：始终是当前可编辑草稿
- 失败后保留原参数，由用户决定是否修改后再次提交

---

## 12. 通知与交互方式

### 12.1 第一阶段通知方案
采用：任务完成提示音 + 站内提示

### 12.2 实现方式
- 后端任务完成后把状态写库
- 前端轮询任务状态
- 发现从 running 变 success/failed 时：
  - 弹系统提示
  - 播放提示音

### 12.3 Agent 入口交互
前端使用右下角悬浮的 Q 版 Agent 入口：

作用：
1. 主动提示：缺参数、任务完成、建议补角色模板
2. 快捷协助：润色 Prompt、拆分镜、补动作表情
3. 统一入口：点开后展开聊天/指令面板

要求：
- 默认静态
- 关键时刻才动
- 不打扰主操作流

---

## 13. 前端页面流

第一期最小页面流为 4 页：

1. 项目列表页
   - 查看项目
   - 进入项目

2. 项目工作台
   - 平台选择
   - 分镜脚本管理
   - 角色资产管理

3. 生成页
   - 选择通用模板
   - 查看 Agent 生成的 Prompt
   - 手动微调并提交生成

4. 结果页 / 资产页
   - 查看任务状态
   - 预览生成结果
   - 归档资产

核心原则：先工作台，再生成，再看结果。

---

## 14. Redis 使用场景

### 14.1 第一阶段 Redis 动机

1. 缓存 Prompt 模板
2. 缓存项目上下文
3. 缓存任务状态
4. 生成接口限流
5. 防重复提交 / 幂等控制

### 14.2 不做的 Redis 场景
- 第一阶段不使用 Redis 承担复杂消息队列职责
- 不把 Redis 当数据库使用

---

## 15. API 设计建议

### 15.1 Auth
- POST /api/auth/register
- POST /api/auth/login

### 15.2 Projects
- POST /api/projects
- GET /api/projects
- GET /api/projects/{id}
- PUT /api/projects/{id}
- DELETE /api/projects/{id}

### 15.3 Characters
- POST /api/characters
- GET /api/characters
- GET /api/characters/{id}
- PUT /api/characters/{id}
- DELETE /api/characters/{id}
- POST /api/projects/{id}/characters

### 15.4 Templates
- GET /api/templates
- POST /api/templates
- GET /api/templates/search

### 15.5 Generation
- POST /api/generation/prompt
- POST /api/generation/submit
- GET /api/tasks/{id}
- GET /api/projects/{id}/tasks

### 15.6 Assets
- GET /api/projects/{id}/assets
- GET /api/assets/{id}

---

## 16. 开发顺序

按“先骨架，再闭环，再增强”的顺序开发。

### 第一阶段
1. 搭后端骨架：Flask + PG + Redis + 用户登录
2. 建表：users / projects / character_assets / templates
3. 做项目工作台相关接口

### 第二阶段
4. 做 Prompt 生成链路
5. 接入 1 个 Provider

### 第三阶段
6. 做 generation_tasks + generated_assets 闭环
7. 再接入第 2 个 Provider

---

## 17. README 需要覆盖的内容

1. 项目简介
2. 技术栈
3. 系统架构图
4. 目录结构说明
5. 本地启动方式
6. 环境变量说明
7. 数据表说明
8. 核心接口示例
9. Provider 接入说明
10. 任务状态流转说明
11. Agent 在系统中的作用说明

---

## 18. 面向简历的项目叙事

### 项目名
AI 创作资产管理与生成工作流平台

### 项目简介
基于 Python / Flask 构建面向 AI 创作场景的后端系统，提供项目化资产管理、剧情脚本与 Prompt 生成、外部创作平台任务提交与结果追踪等能力，并通过 Agent 工作流提升创作流程自动化程度。

### 推荐亮点表述

1. 按 api / service / repository 分层实现后端模块，提升代码可维护性与业务扩展性
2. 设计项目、角色资产、通用模板、任务与结果资产等核心模型，支撑 AI 创作流程的结构化管理
3. 基于 Agent 实现分镜脚本整理与 Prompt 自动编排，减少跨平台创作中的重复劳动
4. 使用 Redis 实现模板缓存、任务状态缓存、限流与防重复提交
5. 通过 Provider Adapter 模式统一对接 Stable Diffusion、NovelAI 等平台，降低业务层与平台参数差异的耦合
6. 补充统一日志、任务状态提示与 README 调用示例，完善开发和调试体验

---

## 19. 给 Codex 的开发约束

在后续使用 Codex 协助开发时，应遵循以下原则：

1. 优先保持分层结构清晰，不要把业务逻辑堆在 Flask route 中
2. 不要过早引入 Celery、MQ、复杂权限系统
3. Provider 层必须通过 Adapter 模式实现，不允许业务层直接拼接平台 payload
4. 第一阶段不做时间轴编辑器、不做多平台自动比选、不做自动记忆写入
5. 任务状态必须遵守既定状态机，不允许 success/failed 回退到 running
6. 资产删除必须遵循“引用模式 / 托管模式”区分，不可误删本地引用源文件
7. Agent 输出必须允许用户微调，不做全黑盒自动化提交

---

## 20. 第一阶段开发建议总结

第一期不是做“完整 AI 创作平台”，而是要证明：

1. 这个系统有明确的项目工作流
2. Agent 能在项目上下文中提供价值
3. 多平台可以通过统一适配层接入
4. 角色资产和通用模板能有效复用
5. 任务与结果能形成完整闭环

只要把这五点跑通，第一版就已经足够有说服力。

