# LabCopilot

LabCopilot 是一个面向高校课题组科研场景的智能协作系统，目标是把“文献解读 -> 实验规划 -> 汇报生成 -> 知识沉淀”串成一个可长期维护的工作流，而不是只做一次性演示页面。

当前仓库已经具备本地可运行的全栈基础：
- `labcopilot-frontend/`: React + Vite 中文前端
- `backend/`: FastAPI 后端，支持上传、解析、解读、规划、汇报和知识库问答

## 快速开始

### 1. 启动后端

```powershell
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

启动后可访问：
- API 文档: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
- 健康检查: [http://127.0.0.1:8000/api/health](http://127.0.0.1:8000/api/health)

### 2. 启动前端

```powershell
cd labcopilot-frontend
npm install
npm run dev
```

前端默认运行在：
- [http://127.0.0.1:5173](http://127.0.0.1:5173)

## 当前核心功能

- 文献解读: 上传论文、提取文本、生成结构化解读
- 个人笔记: 在文献工作区中补充自己的理解和整理
- 实验规划: 根据目标和文献内容生成阶段计划
- 汇报生成: 生成组会提纲、周报或月报草稿
- 知识库问答: 检索已上传资料、分析结果和阶段产出
- 无 Key fallback: 没有外部大模型配置时也可运行和演示

## 文档入口

协作开发请优先看 [docs/README.md](docs/README.md)。

重点文档：
- 项目概览: [docs/PROJECT_OVERVIEW.md](docs/PROJECT_OVERVIEW.md)
- 需求说明: [docs/REQUIREMENTS.md](docs/REQUIREMENTS.md)
- 架构说明: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- 接口说明: [docs/API_SPEC.md](docs/API_SPEC.md)
- 数据模型: [docs/DATA_MODEL.md](docs/DATA_MODEL.md)
- 变更记录: [docs/CHANGELOG.md](docs/CHANGELOG.md)
- 任务协作板: [docs/TASK_BOARD.md](docs/TASK_BOARD.md)

## 当前开发原则

- 前端尽量保持现有风格和页面结构，不做无必要的视觉重构
- 优先保证 MVP 可运行性和真实可维护性
- 新增接口要同步更新 API 文档
- 数据结构变更要同步更新数据模型文档和变更记录
- 在没有 LLM API Key 时，系统仍应通过 fallback 逻辑正常工作
