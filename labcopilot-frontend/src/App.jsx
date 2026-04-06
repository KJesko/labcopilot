import { useCallback, useEffect, useState } from "react";
import "./App.css";
import { apiGet, apiPatchJson, apiPostForm, apiPostJson } from "./api";

const navItems = [
  { key: "dashboard", label: "科研工作台" },
  { key: "literature", label: "文献解读" },
  { key: "experiment", label: "实验规划" },
  { key: "report", label: "汇报生成" },
  { key: "knowledge", label: "知识库" },
];

const defaultTitle =
  "TopoHER: Hierarchical Goal-Conditioned RL with Topological Reward Shaping";
const defaultGoal =
  "在长程导航任务中设计层次化奖励机制，并验证其对样本效率和成功率的提升。";
const defaultProgress =
  "本周完成了文献精读、复现实验环境搭建，并初步跑通 TD3+HER baseline。下一步计划加入拓扑势函数与 ablation 实验。";
const defaultQuestion = "Topo-PBRS 的奖励函数如何设计？";

function App() {
  const [activeTab, setActiveTab] = useState("dashboard");
  const [health, setHealth] = useState(null);
  const [dashboard, setDashboard] = useState(null);
  const [documents, setDocuments] = useState([]);
  const [papers, setPapers] = useState([]);
  const [selectedDocumentId, setSelectedDocumentId] = useState("");
  const [selectedPaperId, setSelectedPaperId] = useState("");
  const [selectedFile, setSelectedFile] = useState(null);
  const [literatureTitle, setLiteratureTitle] = useState(defaultTitle);
  const [analysis, setAnalysis] = useState(null);
  const [paperWorkspace, setPaperWorkspace] = useState(null);
  const [paperNoteId, setPaperNoteId] = useState("");
  const [paperNoteTitle, setPaperNoteTitle] = useState("我的笔记");
  const [paperNoteContent, setPaperNoteContent] = useState("");
  const [experimentGoal, setExperimentGoal] = useState(defaultGoal);
  const [plan, setPlan] = useState(null);
  const [reportType, setReportType] = useState("组会提纲");
  const [reportProgress, setReportProgress] = useState(defaultProgress);
  const [report, setReport] = useState(null);
  const [knowledgeQuestion, setKnowledgeQuestion] = useState(defaultQuestion);
  const [knowledgeResult, setKnowledgeResult] = useState(null);
  const [statusMessage, setStatusMessage] = useState("正在连接后端服务...");
  const [busy, setBusy] = useState({
    bootstrap: true,
    literature: false,
    workspace: false,
    note: false,
    experiment: false,
    report: false,
    knowledge: false,
  });

  const currentAnalysis =
    paperWorkspace?.latest_analysis ||
    (analysis && (!selectedPaperId || analysis.document_id === selectedPaperId) ? analysis : null) ||
    dashboard?.latest_analysis ||
    null;
  const currentPlan = plan || dashboard?.latest_plan || null;
  const currentReport = report || dashboard?.latest_report || null;

  const hydrateNoteEditor = useCallback((workspace) => {
    const editableNote =
      workspace?.notes?.find((note) => note.note_type === "my_summary") ||
      workspace?.notes?.[0] ||
      null;

    setPaperNoteId(editableNote?.id || "");
    setPaperNoteTitle(editableNote?.title || "我的笔记");
    setPaperNoteContent(editableNote?.content || "");
  }, []);

  const loadPaperWorkspace = useCallback(
    async (paperId, options = {}) => {
      if (!paperId) {
        setPaperWorkspace(null);
        hydrateNoteEditor(null);
        return null;
      }

      setBusy((current) => ({ ...current, workspace: true }));
      try {
        const workspace = await apiGet(`/api/papers/${paperId}/workspace`);
        setPaperWorkspace(workspace);
        if (!options.keepTitle && workspace.paper?.title) {
          setLiteratureTitle(workspace.paper.title);
        }
        hydrateNoteEditor(workspace);
        return workspace;
      } catch (error) {
        if (!options.silent) {
          setStatusMessage(error.message);
        }
        return null;
      } finally {
        setBusy((current) => ({ ...current, workspace: false }));
      }
    },
    [hydrateNoteEditor],
  );

  const loadBootstrapData = useCallback(async () => {
    setBusy((current) => ({ ...current, bootstrap: true }));
    try {
      const [healthData, dashboardData, documentData, paperData] = await Promise.all([
        apiGet("/api/health"),
        apiGet("/api/dashboard"),
        apiGet("/api/documents"),
        apiGet("/api/papers"),
      ]);

      const nextDocuments = documentData.documents || [];
      const nextPapers = paperData.papers || [];
      const initialId = nextPapers[0]?.id || nextDocuments[0]?.id || "";

      setHealth(healthData);
      setDashboard(dashboardData);
      setDocuments(nextDocuments);
      setPapers(nextPapers);
      setSelectedDocumentId((current) => current || initialId);
      setSelectedPaperId((current) => current || initialId);
      setStatusMessage("后端已连接，当前项目数据可以直接读写。");
    } catch (error) {
      setStatusMessage(`${error.message} 请先启动后端后再使用系统。`);
    } finally {
      setBusy((current) => ({ ...current, bootstrap: false }));
    }
  }, []);

  useEffect(() => {
    loadBootstrapData();
  }, [loadBootstrapData]);

  useEffect(() => {
    if (!selectedPaperId) {
      setPaperWorkspace(null);
      hydrateNoteEditor(null);
      return;
    }

    loadPaperWorkspace(selectedPaperId, { silent: true, keepTitle: true });
  }, [hydrateNoteEditor, loadPaperWorkspace, selectedPaperId]);

  async function refreshData(nextPaperId = null) {
    const [dashboardData, documentData, paperData] = await Promise.all([
      apiGet("/api/dashboard"),
      apiGet("/api/documents"),
      apiGet("/api/papers"),
    ]);

    const nextDocuments = documentData.documents || [];
    const nextPapers = paperData.papers || [];
    const fallbackId = nextPaperId || selectedPaperId || nextPapers[0]?.id || nextDocuments[0]?.id || "";

    setDashboard(dashboardData);
    setDocuments(nextDocuments);
    setPapers(nextPapers);
    setSelectedDocumentId(fallbackId);
    setSelectedPaperId(fallbackId);
  }

  function showStatus(message) {
    setStatusMessage(message);
  }

  async function handleLiteratureAnalyze() {
    setBusy((current) => ({ ...current, literature: true }));
    try {
      let paperId = selectedPaperId || selectedDocumentId;

      if (selectedFile) {
        const formData = new FormData();
        formData.append("file", selectedFile);
        const uploadData = await apiPostForm("/api/papers/upload", formData);
        paperId = uploadData.paper.id;
        setSelectedPaperId(paperId);
        setSelectedDocumentId(paperId);
        setLiteratureTitle(uploadData.paper.title || literatureTitle);
        setSelectedFile(null);
      }

      const payload = paperId
        ? { document_id: paperId }
        : { title: literatureTitle, text: literatureTitle };

      const response = await apiPostJson("/api/literature/analyze", payload);
      const nextAnalysis = response.analysis;
      setAnalysis(nextAnalysis);
      setExperimentGoal(`${nextAnalysis.title}：${nextAnalysis.core_problem}`);
      setKnowledgeQuestion(`${nextAnalysis.title} 的方法亮点和复现难点分别是什么？`);
      await refreshData(paperId);
      if (paperId) {
        await loadPaperWorkspace(paperId, { silent: true, keepTitle: true });
      }
      showStatus("文献解读已完成。");
    } catch (error) {
      showStatus(error.message);
    } finally {
      setBusy((current) => ({ ...current, literature: false }));
    }
  }

  async function handleSavePaperNote() {
    if (!selectedPaperId) {
      showStatus("请先选择或上传论文，再保存笔记。");
      return;
    }

    setBusy((current) => ({ ...current, note: true }));
    try {
      const payload = {
        title: paperNoteTitle.trim() || null,
        content: paperNoteContent,
        source_chunk_ids_json: [],
      };

      const response = paperNoteId
        ? await apiPatchJson(`/api/papers/${selectedPaperId}/notes/${paperNoteId}`, payload)
        : await apiPostJson(`/api/papers/${selectedPaperId}/notes`, {
            note_type: "my_summary",
            created_by: "frontend-user",
            ...payload,
          });

      setPaperNoteId(response.note.id);
      await refreshData(selectedPaperId);
      await loadPaperWorkspace(selectedPaperId, { silent: true, keepTitle: true });
      showStatus("个人笔记已保存。");
    } catch (error) {
      showStatus(error.message);
    } finally {
      setBusy((current) => ({ ...current, note: false }));
    }
  }

  async function handleExperimentPlan() {
    setBusy((current) => ({ ...current, experiment: true }));
    try {
      const response = await apiPostJson("/api/experiment/plan", {
        goal: experimentGoal,
        document_id: selectedDocumentId || null,
      });
      setPlan(response.plan);
      await refreshData();
      showStatus("实验规划已生成。");
    } catch (error) {
      showStatus(error.message);
    } finally {
      setBusy((current) => ({ ...current, experiment: false }));
    }
  }

  async function handleReportGenerate() {
    setBusy((current) => ({ ...current, report: true }));
    try {
      const response = await apiPostJson("/api/report/generate", {
        progress: reportProgress,
        report_type: reportType,
        document_id: selectedDocumentId || null,
      });
      setReport(response.report);
      await refreshData();
      showStatus(`${reportType} 已生成。`);
    } catch (error) {
      showStatus(error.message);
    } finally {
      setBusy((current) => ({ ...current, report: false }));
    }
  }

  async function handleKnowledgeAsk() {
    setBusy((current) => ({ ...current, knowledge: true }));
    try {
      const response = await apiPostJson("/api/knowledge/ask", {
        question: knowledgeQuestion,
      });
      setKnowledgeResult(response.result);
      showStatus("知识库已返回问答结果。");
    } catch (error) {
      showStatus(error.message);
    } finally {
      setBusy((current) => ({ ...current, knowledge: false }));
    }
  }

  function handlePaperChange(event) {
    const paperId = event.target.value;
    const paper = papers.find((item) => item.id === paperId);

    setSelectedPaperId(paperId);
    setSelectedDocumentId(paperId);
    setAnalysis(null);
    setPaperWorkspace(null);
    setLiteratureTitle(paper?.title || defaultTitle);
    setPaperNoteId("");
    setPaperNoteTitle("我的笔记");
    setPaperNoteContent("");
  }

  const stats = dashboard?.stats || [];
  const documentCount = stats[0]?.value || documents.length || 0;
  const analysisCount = stats[1]?.value || 0;
  const planCount = stats[2]?.value || 0;
  const reportCount = stats[3]?.value || 0;

  const documentCoverage =
    documentCount > 0 ? Math.min(100, Math.round((analysisCount / documentCount) * 100)) : 0;
  const planCoverage = Math.min(100, planCount * 20 + 20);
  const reportCoverage = Math.min(100, reportCount * 20 + 20);

  return (
    <div className="app">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-icon">LC</div>
          <div>
            <h1 className="logo">LabCopilot</h1>
            <p className="subtitle">校园科研学习协作智能体</p>
          </div>
        </div>

        <div className="nav-title">导航</div>

        {navItems.map((item) => (
          <button
            key={item.key}
            className={`nav-btn ${activeTab === item.key ? "active" : ""}`}
            onClick={() => setActiveTab(item.key)}
          >
            {item.label}
          </button>
        ))}

        <div className="sidebar-tip">
          <h4>系统状态</h4>
          <p>{health ? "后端已连接。" : "后端未连接。"}</p>
          <p>{statusMessage}</p>
        </div>
      </aside>

      <main className="main">
        <header className="topbar">
          <div>
            <h2 className="page-title">高校课题组科研智能工作台</h2>
            <p className="page-desc">
              面向校园科研场景，支持从文献理解、实验规划到组会汇报的全流程辅助
            </p>
          </div>
          <div className="topbar-actions">
            <input className="search-box" placeholder="搜索论文、实验、汇报..." />
            <button className="ghost-btn" onClick={() => setActiveTab("literature")}>
              导入资料
            </button>
            <button className="primary-btn" onClick={() => setActiveTab("experiment")}>
              新建任务
            </button>
          </div>
        </header>

        {activeTab === "dashboard" && (
          <div>
            <section className="hero">
              <div>
                <span className="hero-badge">AI for Campus Research</span>
                <h3>从文献到实验再到汇报的一体化科研辅助</h3>
                <p>
                  LabCopilot 聚焦高校课题组真实科研流程，帮助学生完成文献解读、实验拆解、
                  周报月报整理与知识沉淀。
                </p>
                <div className="hero-actions">
                  <button className="primary-btn" onClick={() => setActiveTab("literature")}>
                    开始一次科研任务
                  </button>
                  <button className="ghost-btn" onClick={loadBootstrapData}>
                    刷新项目数据
                  </button>
                </div>
              </div>
              <div className="hero-panel">
                <div className="hero-panel-title">当前工作流</div>
                <div className="hero-step">1. 上传目标论文或输入研究主题</div>
                <div className="hero-step">2. 自动提取方法亮点与复现难点</div>
                <div className="hero-step">3. 生成实验路线与关键指标</div>
                <div className="hero-step">4. 输出组会提纲并沉淀到知识库</div>
              </div>
            </section>

            <section className="stats-grid">
              {stats.map((item) => (
                <div className="stat-card" key={item.label}>
                  <div className="stat-title">{item.label}</div>
                  <div className="stat-value">{item.value}</div>
                  <div className="stat-sub">{item.hint}</div>
                </div>
              ))}
            </section>

            <section className="two-col">
              <div className="panel">
                <h3>核心科研闭环</h3>
                <div className="feature-grid">
                  <div className="feature-card">
                    <h4>文献理解</h4>
                    <p>上传论文后自动提炼摘要、方法亮点、实验设置与复现难点。</p>
                  </div>
                  <div className="feature-card">
                    <h4>实验规划</h4>
                    <p>根据研究目标自动拆解任务阶段、baseline、指标与风险点。</p>
                  </div>
                  <div className="feature-card">
                    <h4>汇报生成</h4>
                    <p>自动生成组会提纲、周报月报草稿和 PPT 页面结构建议。</p>
                  </div>
                </div>
              </div>

              <div className="panel">
                <h3>今日待办</h3>
                <div className="todo-item">确认任务定义与评价指标</div>
                <div className="todo-item">统一 baseline 与实验环境</div>
                <div className="todo-item">梳理奖励函数实现逻辑</div>
                <div className="todo-item">生成本周组会汇报提纲</div>
                <button className="primary-btn full-width" onClick={() => setActiveTab("report")}>
                  一键进入汇报生成
                </button>
              </div>
            </section>

            <section className="two-col">
              <div className="panel">
                <h3>最近上传的资料</h3>
                {documents.slice(0, 3).map((item) => (
                  <div className="list-card" key={item.id}>
                    <div>
                      <strong>{item.title}</strong>
                      <p>
                        状态：{item.source_type === "uploaded" ? "已上传" : "系统资料"} · 类型：
                        {item.content_type} · {item.created_at}
                      </p>
                    </div>
                  </div>
                ))}
              </div>

              <div className="panel">
                <h3>课题组知识沉淀</h3>
                <div className="progress-block">
                  <div className="progress-label">
                    <span>文献解析覆盖度</span>
                    <span>{documentCoverage}%</span>
                  </div>
                  <div className="progress-bar">
                    <div className="progress-fill" style={{ width: `${documentCoverage}%` }}></div>
                  </div>
                </div>

                <div className="progress-block">
                  <div className="progress-label">
                    <span>实验模板复用率</span>
                    <span>{planCoverage}%</span>
                  </div>
                  <div className="progress-bar">
                    <div className="progress-fill" style={{ width: `${planCoverage}%` }}></div>
                  </div>
                </div>

                <div className="progress-block">
                  <div className="progress-label">
                    <span>汇报自动生成完成度</span>
                    <span>{reportCoverage}%</span>
                  </div>
                  <div className="progress-bar">
                    <div className="progress-fill" style={{ width: `${reportCoverage}%` }}></div>
                  </div>
                </div>

                <div className="info-box">
                  系统当前沉淀 <strong>{documentCount}</strong> 份资料、<strong>{analysisCount}</strong>{" "}
                  份文献解读、<strong>{planCount}</strong> 份实验规划、<strong>{reportCount}</strong>{" "}
                  份汇报草稿。
                </div>
              </div>
            </section>
          </div>
        )}

        {activeTab === "literature" && (
          <div>
            <section className="section-header">
              <h3>文献解读模块</h3>
              <p>上传论文或选择已有资料，自动抽取核心问题、方法亮点，并支持个人笔记整理。</p>
            </section>

            <section className="two-col">
              <div className="panel">
                <h3>上传与解析</h3>
                <label className="upload-box">
                  <input
                    type="file"
                    accept=".pdf,.txt,.md"
                    onChange={(event) => setSelectedFile(event.target.files?.[0] || null)}
                  />
                  <div className="upload-icon">↑</div>
                  <p>{selectedFile ? selectedFile.name : "拖拽论文 PDF 到这里，或点击上传"}</p>
                  <span>支持会议论文、arXiv、组内技术文档</span>
                </label>

                <select className="input field-gap" value={selectedPaperId} onChange={handlePaperChange}>
                  <option value="">不选择已有资料，直接分析标题</option>
                  {papers.map((item) => (
                    <option key={item.id} value={item.id}>
                      {item.title}
                    </option>
                  ))}
                </select>

                <input
                  className="input"
                  value={literatureTitle}
                  onChange={(event) => setLiteratureTitle(event.target.value)}
                />
                <button
                  className="primary-btn action-gap"
                  onClick={handleLiteratureAnalyze}
                  disabled={busy.literature}
                >
                  {busy.literature ? "正在解析..." : "开始智能解析"}
                </button>

                {paperWorkspace?.paper && (
                  <div className="info-box action-gap">
                    当前工作区：{paperWorkspace.paper.title}
                    <br />
                    解析状态：{paperWorkspace.paper.parse_status} · AI 解读：
                    {paperWorkspace.history_counts.analyses} 条 · 笔记：
                    {paperWorkspace.history_counts.notes} 条
                  </div>
                )}
              </div>

              <div className="panel">
                <h3>论文智能解读结果</h3>
                {currentAnalysis ? (
                  <>
                    <div className="result-card">
                      <h4>摘要</h4>
                      <p>{currentAnalysis.summary}</p>
                    </div>
                    <div className="result-card">
                      <h4>核心问题</h4>
                      <p>{currentAnalysis.core_problem}</p>
                    </div>
                    <div className="result-card">
                      <h4>方法亮点</h4>
                      <p>{(currentAnalysis.method_highlights || []).join("；")}</p>
                    </div>
                    <div className="result-card">
                      <h4>复现难点</h4>
                      <p>{(currentAnalysis.reproduction_challenges || []).join("；")}</p>
                    </div>
                    <div className="result-card">
                      <h4>建议下一步</h4>
                      <p>{(currentAnalysis.next_steps || []).join("；")}</p>
                    </div>
                  </>
                ) : (
                  <div className="result-card">
                    <h4>等待解析</h4>
                    <p>上传文献或选择已有资料后，系统会在这里返回结构化解读结果。</p>
                  </div>
                )}

                <div className="result-card">
                  <h4>我的笔记</h4>
                  <input
                    className="input field-gap"
                    value={paperNoteTitle}
                    onChange={(event) => setPaperNoteTitle(event.target.value)}
                    placeholder="笔记标题"
                    disabled={!selectedPaperId}
                  />
                  <textarea
                    className="textarea compact-textarea"
                    value={paperNoteContent}
                    onChange={(event) => setPaperNoteContent(event.target.value)}
                    placeholder="在这里补充你的理解、存疑点、复现想法或组会表达。"
                    disabled={!selectedPaperId}
                  />
                  <button
                    className="primary-btn action-gap"
                    onClick={handleSavePaperNote}
                    disabled={busy.note || !selectedPaperId}
                  >
                    {busy.note ? "保存中..." : paperNoteId ? "更新笔记" : "保存笔记"}
                  </button>
                </div>

                {paperWorkspace?.chunk_previews?.length > 0 && (
                  <div className="result-card">
                    <h4>原文片段预览</h4>
                    {paperWorkspace.chunk_previews.slice(0, 2).map((item) => (
                      <div className="source-card workspace-source" key={item.id}>
                        <strong>片段 {item.chunk_index + 1}</strong>
                        <p>{item.text}</p>
                      </div>
                    ))}
                  </div>
                )}

                {paperWorkspace?.notes?.length > 0 && (
                  <div className="result-card">
                    <h4>已有笔记</h4>
                    {paperWorkspace.notes.slice(0, 3).map((item) => (
                      <div className="list-card workspace-note" key={item.id}>
                        <strong>{item.title || "未命名笔记"}</strong>
                        <p>{item.content || "暂无内容"}</p>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            </section>
          </div>
        )}

        {activeTab === "experiment" && (
          <div>
            <section className="section-header">
              <h3>实验规划模块</h3>
              <p>将研究目标自动拆解成实验阶段、关键风险、baseline 与评测计划。</p>
            </section>

            <section className="two-col">
              <div className="panel">
                <h3>输入研究目标</h3>
                <textarea
                  className="textarea"
                  value={experimentGoal}
                  onChange={(event) => setExperimentGoal(event.target.value)}
                />
                <div className="tag-row">
                  <span className="tag">RL</span>
                  <span className="tag">长时程任务</span>
                  <span className="tag">样本效率</span>
                  <span className="tag">复现实验</span>
                </div>
                <button
                  className="primary-btn"
                  onClick={handleExperimentPlan}
                  disabled={busy.experiment}
                >
                  {busy.experiment ? "生成中..." : "生成实验计划"}
                </button>
              </div>

              <div className="panel">
                <h3>实验路线图</h3>
                {currentPlan ? (
                  currentPlan.milestones.map((item) => (
                    <div className="timeline-card" key={`${item.phase}-${item.title}`}>
                      <h4>
                        {item.phase}：{item.title}
                      </h4>
                      <p>{item.tasks.join("；")}</p>
                      <span className={`status ${item.status === "进行中" ? "doing" : "waiting"}`}>
                        {item.status}
                      </span>
                    </div>
                  ))
                ) : (
                  <div className="timeline-card">
                    <h4>等待规划生成</h4>
                    <p>生成实验计划后，这里会展示阶段拆解与执行建议。</p>
                    <span className="status waiting">待开始</span>
                  </div>
                )}
              </div>
            </section>

            <section className="three-col">
              <div className="panel small-panel">
                <h3>推荐指标</h3>
                <p>
                  {currentPlan
                    ? currentPlan.metrics.join("。")
                    : "成功率、样本效率、收敛稳定性、跨地图泛化。"}
                </p>
              </div>
              <div className="panel small-panel">
                <h3>推荐 Baseline</h3>
                <p>
                  {currentPlan
                    ? currentPlan.baselines.join("。")
                    : "TD3+HER、SAC+HER、dense reward、Euclidean shaping。"}
                </p>
              </div>
              <div className="panel small-panel">
                <h3>风险提醒</h3>
                <p>
                  {currentPlan
                    ? currentPlan.risks.join("；")
                    : "环境不一致、奖励泄漏、复现设置偏差、计算资源不足。"}
                </p>
              </div>
            </section>
          </div>
        )}

        {activeTab === "report" && (
          <div>
            <section className="section-header">
              <h3>汇报生成模块</h3>
              <p>根据文献理解、实验进展和个人输入，自动生成组会提纲、周报与月报草稿。</p>
            </section>

            <section className="two-col">
              <div className="panel">
                <h3>输入本周进展</h3>
                <select
                  className="input field-gap"
                  value={reportType}
                  onChange={(event) => setReportType(event.target.value)}
                >
                  <option value="组会提纲">组会提纲</option>
                  <option value="周报">周报</option>
                  <option value="月报">月报</option>
                </select>
                <textarea
                  className="textarea"
                  value={reportProgress}
                  onChange={(event) => setReportProgress(event.target.value)}
                />
                <div className="tag-row">
                  <span className="tag">周报</span>
                  <span className="tag">组会</span>
                  <span className="tag">月报</span>
                </div>
                <button
                  className="primary-btn"
                  onClick={handleReportGenerate}
                  disabled={busy.report}
                >
                  {busy.report ? "生成中..." : "生成汇报草稿"}
                </button>
              </div>

              <div className="panel">
                <h3>自动生成结果</h3>
                {currentReport ? (
                  <>
                    <div className="result-card">
                      <h4>{currentReport.title}</h4>
                      <p>{currentReport.summary}</p>
                    </div>
                    <div className="result-card">
                      <h4>提纲结构</h4>
                      <ol>
                        {currentReport.outline.map((item) => (
                          <li key={item}>{item}</li>
                        ))}
                      </ol>
                    </div>
                    <div className="result-card">
                      <h4>内容摘要</h4>
                      <p>{currentReport.sections.map((item) => item.content).join(" ")}</p>
                    </div>
                  </>
                ) : (
                  <div className="result-card">
                    <h4>等待生成</h4>
                    <p>输入进展后，这里会显示自动生成的组会提纲或周报内容。</p>
                  </div>
                )}
              </div>
            </section>
          </div>
        )}

        {activeTab === "knowledge" && (
          <div>
            <section className="section-header">
              <h3>课题组知识库</h3>
              <p>沉淀论文解读、实验经验、组会资料与课题组规范，支持可追溯问答。</p>
            </section>

            <section className="two-col">
              <div className="panel">
                <h3>知识检索</h3>
                <textarea
                  className="textarea compact-textarea"
                  value={knowledgeQuestion}
                  onChange={(event) => setKnowledgeQuestion(event.target.value)}
                />
                <div className="info-box">
                  当前问答会综合检索已上传资料、文献解读结果、实验规划以及汇报草稿。
                </div>
                <button
                  className="primary-btn"
                  onClick={handleKnowledgeAsk}
                  disabled={busy.knowledge}
                >
                  {busy.knowledge ? "检索中..." : "开始问答"}
                </button>
              </div>

              <div className="panel">
                <h3>问答结果与来源</h3>
                {knowledgeResult ? (
                  <>
                    <div className="result-card">
                      <h4>示例回答</h4>
                      <p>{knowledgeResult.answer}</p>
                    </div>

                    {knowledgeResult.sources.length > 0 ? (
                      knowledgeResult.sources.map((item) => (
                        <div className="source-card" key={`${item.reference_id}-${item.title}`}>
                          <strong>
                            {item.type}：{item.title}
                          </strong>
                          <p>{item.snippet}</p>
                        </div>
                      ))
                    ) : (
                      <div className="source-card">
                        <strong>暂无直接命中来源</strong>
                        <p>可以换一个更具体的问题，或先上传资料再查询。</p>
                      </div>
                    )}
                  </>
                ) : (
                  <div className="result-card">
                    <h4>等待提问</h4>
                    <p>输入问题后，系统会返回答案并列出来源条目。</p>
                  </div>
                )}
              </div>
            </section>
          </div>
        )}
      </main>
    </div>
  );
}

export default App;
