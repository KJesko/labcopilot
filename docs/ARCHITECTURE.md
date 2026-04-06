# Architecture

## 1. 总体结构

LabCopilot 当前采用前后端分离的本地开发结构：

- 前端: React + Vite
- 后端: FastAPI
- 存储: 当前以本地 JSON 为主，逐步迁移到 SQLite
- 文件: 本地上传文件保存在 `backend/data/uploads/`

## 2. 代码目录

### 前端

- `labcopilot-frontend/src/App.jsx`
  - 当前主要页面入口
- `labcopilot-frontend/src/api.js`
  - 前端请求封装

### 后端

- `backend/app/main.py`
  - FastAPI 路由入口
- `backend/app/services.py`
  - 现有 MVP 业务逻辑
- `backend/app/paper_workspace_service.py`
  - 文献工作区相关逻辑
- `backend/app/store.py`
  - 当前 JSON 存储
- `backend/app/db.py`
  - SQLite / SQLAlchemy 初始化入口
- `backend/app/models/`
  - 后续数据库模型
- `backend/app/schemas/`
  - Pydantic schema

## 3. 当前运行架构

```text
Frontend (React/Vite)
    ↓ HTTP /api
Backend (FastAPI)
    ↓
Service Layer
    ↓
JSON Store / Upload Files
```

## 4. 文献模块架构

### 当前文献工作流

1. 用户上传论文
2. 后端提取文本
3. 系统保存论文记录
4. 用户触发文献解读
5. 系统生成 AI 解读结果
6. 用户在工作区补充个人笔记
7. 工作区数据供后续实验规划、汇报生成和问答复用

### 当前工作区接口层

- `POST /api/papers/upload`
- `GET /api/papers`
- `GET /api/papers/{paper_id}/workspace`
- `POST /api/papers/{paper_id}/notes`
- `PATCH /api/papers/{paper_id}/notes/{note_id}`

## 5. 数据层策略

### 当前状态

- 业务运行仍以 JSON 存储为主
- 这样可以保证本地 MVP 稳定运行

### 迁移方向

- 用 SQLite 取代不断扩张的 JSON 存储
- 用 SQLAlchemy 管理模型和关系
- 逐步把 `papers / analyses / notes / questions / chunks` 正式落到数据库

### 迁移原则

- 优先保持现有接口可用
- 新功能可先兼容 JSON
- 在不影响前端使用的前提下渐进迁移

## 6. LLM 与 fallback 策略

系统必须同时支持两种模式：

- `LLM 模式`
  - 配置兼容 OpenAI Chat Completions 的接口时优先使用

- `fallback 模式`
  - 没有外部模型配置时，使用本地规则和 mock 逻辑

这条原则很重要，因为它既保证演示完整，也保证本地开发不被 API Key 阻塞。

## 7. 前端约束

- 优先保持当前页面风格和布局
- 避免大幅视觉重构
- 新功能尽量以“接线”和“小范围补充交互”为主

## 8. 协作建议

- 前端改动前，先确认是否影响现有页面结构
- 后端新增接口前，先更新接口文档
- 数据结构改动前，先更新数据模型文档
- 重要架构取舍必须记录到本文件
