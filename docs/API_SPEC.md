# API Specification

## 1. 说明

本文件维护 LabCopilot 当前已实现接口和已规划接口。

约定：
- 当前可用接口标记为 `implemented`
- 已设计但未接入前端或未落地的接口标记为 `planned`

## 2. 通用信息

- Base URL: `http://127.0.0.1:8000`
- 文档地址: `/docs`
- 当前接口风格: REST 风格，返回 JSON

## 3. 已实现接口

### 系统接口

#### `GET /api/health`

- status: `implemented`
- 说明: 健康检查

#### `GET /api/dashboard`

- status: `implemented`
- 说明: 获取首页统计与摘要信息

### 文档与论文接口

#### `GET /api/documents`

- status: `implemented`
- 说明: 获取旧版文档列表

#### `POST /api/documents/upload`

- status: `implemented`
- 说明: 上传资料到旧版文档流

#### `POST /api/papers/upload`

- status: `implemented`
- 说明: 上传论文并创建 paper workspace
- request:
  - `multipart/form-data`
  - `file`
- response:
  - `message`
  - `paper`

#### `GET /api/papers`

- status: `implemented`
- 说明: 获取论文工作区列表
- response fields:
  - `id`
  - `title`
  - `abstract`
  - `parse_status`
  - `analysis_status`
  - `note_status`
  - `analysis_count`
  - `note_count`

#### `GET /api/papers/{paper_id}/workspace`

- status: `implemented`
- 说明: 获取单篇论文工作区详情
- response fields:
  - `paper`
  - `latest_analysis`
  - `analyses`
  - `notes`
  - `chunk_previews`
  - `recent_questions`
  - `history_counts`

#### `POST /api/papers/{paper_id}/notes`

- status: `implemented`
- 说明: 新建论文笔记
- request fields:
  - `note_type`
  - `title`
  - `content`
  - `source_chunk_ids_json`
  - `created_by`

#### `PATCH /api/papers/{paper_id}/notes/{note_id}`

- status: `implemented`
- 说明: 更新论文笔记
- request fields:
  - `title`
  - `content`
  - `source_chunk_ids_json`

### 文献解读接口

#### `POST /api/literature/analyze`

- status: `implemented`
- 说明: 生成文献解读结果
- request:
  - `document_id` 或 `title/text`

### 实验规划接口

#### `POST /api/experiment/plan`

- status: `implemented`
- 说明: 生成实验规划

### 汇报生成接口

#### `POST /api/report/generate`

- status: `implemented`
- 说明: 生成组会提纲、周报或月报

### 知识库问答接口

#### `POST /api/knowledge/ask`

- status: `implemented`
- 说明: 知识库问答

### 演示辅助接口

#### `POST /api/demo/reset`

- status: `implemented`
- 说明: 重置种子数据

## 4. 已规划接口

### 文献工作区

#### `GET /api/papers/{paper_id}`

- status: `planned`
- 说明: 获取论文主记录，不带完整 workspace

#### `POST /api/papers/{paper_id}/analyze`

- status: `planned`
- 说明: 用新工作区语义触发论文解读

#### `GET /api/papers/{paper_id}/analyses`

- status: `planned`
- 说明: 查看论文历史分析版本

#### `GET /api/papers/{paper_id}/notes`

- status: `planned`
- 说明: 获取论文全部笔记

#### `PATCH /api/papers/{paper_id}/meta`

- status: `planned`
- 说明: 更新论文标签、状态、标题等元信息

#### `POST /api/papers/{paper_id}/ask`

- status: `planned`
- 说明: 对单篇论文做追问

## 5. 当前前端接入状态

- 文献页面已接入:
  - `GET /api/papers`
  - `GET /api/papers/{paper_id}/workspace`
  - `POST /api/papers/upload`
  - `POST/PATCH /api/papers/{paper_id}/notes`

- 旧功能仍使用:
  - `POST /api/literature/analyze`
  - `POST /api/experiment/plan`
  - `POST /api/report/generate`
  - `POST /api/knowledge/ask`

## 6. 更新规则

- 新增接口时，必须补充路径、状态、请求字段和返回字段
- 删除接口时，必须注明替代方案
- 改动接口返回结构时，必须同步通知前端并记录到 `CHANGELOG.md`
