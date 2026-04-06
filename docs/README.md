# Docs Guide

这个目录用于维护 LabCopilot 的协作开发文档，目标不是写“好看的说明书”，而是让团队成员可以快速理解项目、分工并行开发、同步最新变更。

## 建议阅读顺序

1. [PROJECT_OVERVIEW.md](PROJECT_OVERVIEW.md)
2. [REQUIREMENTS.md](REQUIREMENTS.md)
3. [ARCHITECTURE.md](ARCHITECTURE.md)
4. [API_SPEC.md](API_SPEC.md)
5. [DATA_MODEL.md](DATA_MODEL.md)
6. [TASK_BOARD.md](TASK_BOARD.md)
7. [CHANGELOG.md](CHANGELOG.md)

## 每份文档的用途

- `PROJECT_OVERVIEW.md`
  - 解释项目为什么存在、为谁服务、当前做到哪一步

- `REQUIREMENTS.md`
  - 维护功能需求、非功能需求、边界和暂不做内容

- `ARCHITECTURE.md`
  - 解释前后端、数据层、LLM/fallback 和模块之间的关系

- `API_SPEC.md`
  - 维护当前接口和后续计划接口

- `DATA_MODEL.md`
  - 维护领域对象和存储结构

- `TASK_BOARD.md`
  - 维护当前任务分工、状态和依赖

- `CHANGELOG.md`
  - 维护重要改动记录，方便其他协作者快速同步

## 协作约定

- 新增或修改接口时，必须同步更新 `API_SPEC.md`
- 新增或修改数据结构时，必须同步更新 `DATA_MODEL.md`
- 做出重要技术取舍时，必须同步更新 `ARCHITECTURE.md`
- 每一轮较大改动完成后，补一条 `CHANGELOG.md`
- 开始一项新任务前，先在 `TASK_BOARD.md` 标记负责人和状态

## 状态标记建议

- `todo`: 尚未开始
- `doing`: 正在开发
- `blocked`: 被依赖或问题阻塞
- `done`: 已完成
- `review`: 已完成开发，等待联调或确认
