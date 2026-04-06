# Data Model

## 1. 目标

本文件用于维护 LabCopilot 的核心领域对象，重点是文献工作区的数据结构。

## 2. 当前核心对象

### `paper`

代表一篇论文或一份可作为论文工作区管理的资料。

建议字段：
- `id`
- `title`
- `authors`
- `venue`
- `year`
- `abstract`
- `file_name`
- `file_path`
- `content_type`
- `source_type`
- `parse_status`
- `analysis_status`
- `note_status`
- `user_status`
- `tags_json`
- `created_at`
- `updated_at`

### `paper_chunk`

代表论文正文的切块结果，用于：

- 来源追溯
- 原文片段预览
- 后续 RAG / 检索

建议字段：
- `id`
- `paper_id`
- `chunk_index`
- `section_title`
- `page_start`
- `page_end`
- `text`
- `char_count`
- `created_at`

### `paper_analysis`

代表 AI 针对一篇论文生成的一次结构化解读结果。

建议字段：
- `id`
- `paper_id`
- `version`
- `generator_type`
- `model_name`
- `summary`
- `core_problem`
- `method_highlights_json`
- `experiment_setup`
- `reproduction_challenges_json`
- `next_steps_json`
- `key_terms_json`
- `relevance_to_project`
- `source_chunk_ids_json`
- `created_at`

### `paper_note`

代表用户自己的笔记或整理结果。

建议字段：
- `id`
- `paper_id`
- `note_type`
- `title`
- `content`
- `source_chunk_ids_json`
- `created_by`
- `created_at`
- `updated_at`

建议 `note_type`：
- `my_summary`
- `important_points`
- `reproduction_notes`
- `questions`
- `related_to_my_project`
- `meeting_points`

### `paper_question`

代表针对单篇论文的追问记录。

建议字段：
- `id`
- `paper_id`
- `question`
- `answer`
- `source_chunk_ids_json`
- `generator_type`
- `created_at`

## 3. 当前运行时映射

当前系统运行时仍主要使用本地 JSON 存储。

当前 JSON collections 包括：
- `documents`
- `analyses`
- `plans`
- `reports`
- `qa_logs`
- `paper_chunks`
- `paper_notes`
- `paper_questions`

说明：
- 当前 `paper` 实际上是从 `documents` 语义上派生出来的
- 这是为了先保证接口可用，再逐步迁移到 SQLite

## 4. 关系说明

### 一对多关系

- 一个 `paper` 对应多个 `paper_chunk`
- 一个 `paper` 对应多个 `paper_analysis`
- 一个 `paper` 对应多个 `paper_note`
- 一个 `paper` 对应多个 `paper_question`

## 5. 当前迁移状态

### 已完成

- SQLite/SQLAlchemy 的基础模型和 schema 骨架已建立
- 文献工作区接口已先行兼容 JSON 运行时

### 未完成

- 业务运行尚未完全切换到 SQLite
- 旧版 `documents/analyses` 仍未彻底迁移到新的 `papers/*` 体系

## 6. 迁移原则

- 新接口优先围绕 `paper workspace` 设计
- 旧数据结构可以作为兼容层存在一段时间
- 前端不应直接依赖底层存储细节

## 7. 维护建议

- 任何字段变更都应先更新本文件
- 涉及关系变化时，需同时更新 `ARCHITECTURE.md`
- 完成真正的数据迁移后，要同步更新当前运行时映射说明
