from __future__ import annotations

import io
import json
import os
import re
import textwrap
import urllib.error
import urllib.request
from collections import Counter
from datetime import datetime
from pathlib import Path
from typing import Any, Optional
from uuid import uuid4

from .store import UPLOAD_DIR, store

try:
    from pypdf import PdfReader
except ImportError:  # pragma: no cover - handled by fallback logic
    PdfReader = None


KEY_TERMS = [
    "强化学习",
    "奖励塑形",
    "层次化",
    "导航",
    "知识库",
    "实验规划",
    "组会",
    "汇报",
    "大模型",
    "Agent",
    "workflow",
    "baseline",
    "ablation",
    "样本效率",
    "泛化",
    "复现",
    "topology",
    "reward",
    "scientific",
    "planning",
]


def current_time() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def safe_excerpt(text: str, limit: int = 280) -> str:
    cleaned = re.sub(r"\s+", " ", text).strip()
    return cleaned[:limit] + ("..." if len(cleaned) > limit else "")


def split_sentences(text: str) -> list[str]:
    cleaned = re.sub(r"\s+", " ", text).strip()
    parts = re.split(r"(?<=[。！？.!?])\s+", cleaned)
    return [part.strip() for part in parts if part.strip()]


def top_keywords(text: str, limit: int = 6) -> list[str]:
    hits = [term for term in KEY_TERMS if term.lower() in text.lower()]
    if len(hits) >= limit:
        return hits[:limit]

    english_terms = re.findall(r"\b[A-Za-z][A-Za-z0-9+\-]{2,}\b", text)
    chinese_terms = re.findall(r"[\u4e00-\u9fff]{2,6}", text)
    counts = Counter(
        token
        for token in english_terms + chinese_terms
        if len(token) > 1 and token.lower() not in {"the", "and", "with", "this"}
    )
    for token, _ in counts.most_common(limit * 2):
        if token not in hits:
            hits.append(token)
        if len(hits) >= limit:
            break
    return hits[:limit]


def pick_sentence(sentences: list[str], preferred_terms: list[str], default: str) -> str:
    for sentence in sentences:
        if any(term.lower() in sentence.lower() for term in preferred_terms):
            return sentence
    return sentences[0] if sentences else default


def pick_sentences(sentences: list[str], preferred_terms: list[str], fallback_prefix: str) -> list[str]:
    picked = []
    for sentence in sentences:
        if any(term.lower() in sentence.lower() for term in preferred_terms):
            picked.append(sentence)
        if len(picked) == 3:
            break
    if picked:
        return picked
    base = sentences[:3]
    if base:
        return base
    return [fallback_prefix]


def ensure_list(value: Any, fallback: list[str]) -> list[str]:
    if isinstance(value, list):
        items = [str(item).strip() for item in value if str(item).strip()]
        return items or fallback
    return fallback


def openai_chat_completion(system_prompt: str, user_prompt: str) -> Optional[dict[str, Any]]:
    api_key = os.getenv("OPENAI_API_KEY")
    model = os.getenv("OPENAI_MODEL")
    if not api_key or not model:
        return None

    base_url = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1").rstrip("/")
    payload = {
        "model": model,
        "temperature": 0.3,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        "response_format": {"type": "json_object"},
    }
    request = urllib.request.Request(
        f"{base_url}/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=25) as response:
            body = json.loads(response.read().decode("utf-8"))
            content = body["choices"][0]["message"]["content"]
            return json.loads(content)
    except (urllib.error.URLError, KeyError, ValueError, TimeoutError):
        return None


def extract_text_from_upload(filename: str, content: bytes) -> str:
    suffix = Path(filename).suffix.lower()
    if suffix == ".pdf" and PdfReader is not None:
        try:
            reader = PdfReader(io.BytesIO(content))
            text = "\n".join((page.extract_text() or "") for page in reader.pages)
            text = re.sub(r"\s+", " ", text).strip()
            if text:
                return text
        except Exception:
            pass

    for encoding in ("utf-8", "gb18030", "latin-1"):
        try:
            text = content.decode(encoding)
            text = re.sub(r"\s+", " ", text).strip()
            if text:
                return text
        except UnicodeDecodeError:
            continue

    return (
        f"已上传文件《{filename}》，当前环境未能直接提取完整正文。"
        "系统将使用文件名、大小和默认科研模板完成演示分析。"
    )


def create_document(filename: str, content_type: str, content: bytes) -> dict[str, Any]:
    payload = store.load()
    document_id = uuid4().hex
    saved_name = f"{document_id}_{filename}"
    file_path = UPLOAD_DIR / saved_name
    file_path.write_bytes(content)

    text = extract_text_from_upload(filename, content)
    title_guess = Path(filename).stem.replace("_", " ").replace("-", " ").strip() or "未命名资料"
    document = {
        "id": document_id,
        "title": title_guess,
        "filename": filename,
        "stored_path": str(file_path),
        "source_type": "uploaded",
        "content_type": content_type or "application/octet-stream",
        "text": text,
        "excerpt": safe_excerpt(text),
        "created_at": current_time(),
    }
    payload["documents"].insert(0, document)
    store.save(payload)
    return document


def find_document(document_id: str) -> Optional[dict[str, Any]]:
    payload = store.load()
    for document in payload["documents"]:
        if document["id"] == document_id:
            return document
    return None


def list_documents() -> list[dict[str, Any]]:
    payload = store.load()
    return payload["documents"]


def literature_analysis_fallback(title: str, text: str) -> dict[str, Any]:
    sentences = split_sentences(text)
    keywords = top_keywords(text)
    summary = " ".join(sentences[:2]) if sentences else f"系统围绕《{title}》生成了一份科研导向的摘要。"

    problem = pick_sentence(
        sentences,
        ["问题", "挑战", "challenge", "解决", "稀疏奖励", "workflow"],
        f"《{title}》主要聚焦一个待解决的科研任务，并尝试提出可复现的解决方案。",
    )
    highlights = pick_sentences(
        sentences,
        ["提出", "方法", "framework", "approach", "结合", "agent", "topology"],
        "该工作强调方法设计、流程拆解与指标验证的结合。",
    )
    experiment_setup = pick_sentence(
        sentences,
        ["实验", "benchmark", "dataset", "环境", "评测", "结果"],
        "建议围绕统一环境、统一指标和对照 baseline 设计实验方案。",
    )

    challenge_bank = []
    text_lower = text.lower()
    if "强化学习" in text or "rl" in text_lower:
        challenge_bank.extend(
            [
                "训练环境、随机种子与评测脚本需要严格对齐，避免复现结果漂移。",
                "奖励函数和终止条件的实现细节容易影响最终成功率。",
            ]
        )
    if "agent" in text_lower or "workflow" in text_lower:
        challenge_bank.extend(
            [
                "多阶段工作流需要清晰的状态衔接，否则容易出现上下文丢失。",
                "知识检索和自动总结要保留引用来源，方便答辩时追溯。",
            ]
        )
    if not challenge_bank:
        challenge_bank = [
            "需要进一步核对数据来源、实验设置与评价指标，保证方案可复现。",
            "建议先做最小闭环验证，再逐步增加消融实验和泛化测试。",
        ]

    next_steps = [
        "先完成核心 baseline 或对照方法的复现，建立可比较的实验基线。",
        "围绕关键变量设计 2 到 3 组消融实验，突出方法贡献点。",
        "将结论整理为组会提纲和答辩话术，便于比赛演示。",
    ]
    if keywords:
        next_steps[1] = f"优先围绕 {keywords[0]}、{keywords[min(1, len(keywords) - 1)]} 等关键因素做消融对比。"

    return {
        "title": title,
        "summary": summary,
        "core_problem": problem,
        "method_highlights": highlights,
        "experiment_setup": experiment_setup,
        "reproduction_challenges": challenge_bank[:3],
        "next_steps": next_steps,
        "key_terms": keywords,
        "mode": "fallback",
    }


def analyze_literature(
    document_id: Optional[str], title: Optional[str], text: Optional[str]
) -> dict[str, Any]:
    source_text = text or ""
    source_title = title or "未命名文献"
    related_document_id = document_id

    if document_id:
        document = find_document(document_id)
        if document is None:
            raise ValueError("未找到对应文档。")
        source_text = document["text"]
        source_title = document["title"]

    llm_result = openai_chat_completion(
        "你是科研竞赛助手，请把输入的论文文本整理为严格 JSON，字段包括 title, summary, core_problem, method_highlights, experiment_setup, reproduction_challenges, next_steps, key_terms。",
        textwrap.dedent(
            f"""
            标题：{source_title}
            正文：
            {source_text[:6000]}
            """
        ).strip(),
    )
    fallback = literature_analysis_fallback(source_title, source_text)
    result = {
        "id": uuid4().hex,
        "document_id": related_document_id,
        "created_at": current_time(),
        "generated_by": "fallback",
        **fallback,
    }

    if llm_result:
        result.update(
            {
                "title": str(llm_result.get("title") or fallback["title"]),
                "summary": str(llm_result.get("summary") or fallback["summary"]),
                "core_problem": str(llm_result.get("core_problem") or fallback["core_problem"]),
                "method_highlights": ensure_list(llm_result.get("method_highlights"), fallback["method_highlights"]),
                "experiment_setup": str(llm_result.get("experiment_setup") or fallback["experiment_setup"]),
                "reproduction_challenges": ensure_list(
                    llm_result.get("reproduction_challenges"), fallback["reproduction_challenges"]
                ),
                "next_steps": ensure_list(llm_result.get("next_steps"), fallback["next_steps"]),
                "key_terms": ensure_list(llm_result.get("key_terms"), fallback["key_terms"]),
                "mode": "llm",
                "generated_by": "openai-compatible",
            }
        )

    payload = store.load()
    payload["analyses"].insert(0, result)
    store.save(payload)
    return result


def experiment_plan_fallback(goal: str, related_analysis: Optional[dict[str, Any]]) -> dict[str, Any]:
    keywords = top_keywords(goal + " " + json.dumps(related_analysis or {}, ensure_ascii=False))
    objective = f"围绕“{goal.strip()}”构建一个可复现、可汇报、可用于比赛演示的最小实验闭环。"
    milestones = [
        {
            "phase": "阶段 1",
            "title": "问题定义与基线对齐",
            "tasks": [
                "明确任务输入、输出、评价指标和资源约束。",
                "确定 1 到 2 个 baseline，统一训练环境和评测脚本。",
                "整理实验记录模板，保证后续组会和比赛答辩可追溯。",
            ],
            "status": "进行中",
        },
        {
            "phase": "阶段 2",
            "title": "核心方法接入与最小验证",
            "tasks": [
                "实现关键方法模块，并在小规模数据或小地图上先跑通闭环。",
                "记录成功案例与失败案例，形成方法亮点和风险说明。",
                "输出第一版可视化结果，用于前端和比赛 demo 展示。",
            ],
            "status": "待开始",
        },
        {
            "phase": "阶段 3",
            "title": "消融实验与汇报包装",
            "tasks": [
                "围绕关键变量做 2 到 3 组对照实验，突出核心贡献。",
                "整理实验结论、指标表格和可视化截图。",
                "生成组会提纲、周报摘要和答辩话术。",
            ],
            "status": "待开始",
        },
    ]
    metrics = ["成功率", "样本效率", "收敛稳定性", "可解释性", "比赛演示完整度"]
    baselines = ["人工经验方案", "现有 baseline", "去掉关键模块的 ablation 版本"]
    risks = [
        "环境配置不一致会直接影响结果可比性。",
        "方法模块过多会导致 MVP 难以及时跑通，需要优先保证最小闭环。",
        "需要提前准备答辩演示脚本，避免只有代码没有故事线。",
    ]
    if keywords:
        baselines[1] = f"与 {keywords[0]} 相关的经典 baseline"
        metrics[0] = f"{keywords[0]} 任务成功率"

    return {
        "objective": objective,
        "milestones": milestones,
        "metrics": metrics,
        "baselines": baselines,
        "risks": risks,
        "recommended_storyline": [
            "上传文献并自动解读研究问题。",
            "生成实验规划，展示阶段拆解与风险控制。",
            "结合本周进展自动输出组会提纲。",
        ],
        "mode": "fallback",
    }


def create_experiment_plan(goal: str, document_id: Optional[str]) -> dict[str, Any]:
    payload = store.load()
    related_analysis = next((item for item in payload["analyses"] if item.get("document_id") == document_id), None)
    fallback = experiment_plan_fallback(goal, related_analysis)
    plan = {
        "id": uuid4().hex,
        "document_id": document_id,
        "goal": goal,
        "created_at": current_time(),
        "generated_by": "fallback",
        **fallback,
    }
    payload["plans"].insert(0, plan)
    store.save(payload)
    return plan


def report_fallback(
    progress: str, report_type: str, related_analysis: Optional[dict[str, Any]]
) -> dict[str, Any]:
    summary = f"本次{report_type}围绕当前科研进展进行了结构化整理，可直接用于比赛演示或组会汇报。"
    outline = [
        "研究背景与目标",
        "本阶段完成工作",
        "关键结果与观察",
        "风险点与待解决问题",
        "下一步计划",
    ]
    sections = [
        {
            "heading": "研究背景与目标",
            "content": "本阶段工作聚焦于搭建最小科研闭环，目标是把文献理解、实验规划和汇报生成串联起来。",
        },
        {
            "heading": "本阶段完成工作",
            "content": progress.strip(),
        },
        {
            "heading": "关键结果与观察",
            "content": (
                related_analysis["summary"]
                if related_analysis
                else "当前结果表明，MVP 已经具备演示价值，下一步重点是完善关键指标和可视化证据。"
            ),
        },
        {
            "heading": "风险点与待解决问题",
            "content": "需要继续补充对照实验、统一评价标准，并准备答辩时的口头说明。",
        },
        {
            "heading": "下一步计划",
            "content": "继续跑通核心实验、生成新版组会提纲，并完善知识库问答的引用展示。",
        },
    ]
    action_items = [
        "完成 baseline 与核心方法的对比表。",
        "补齐 1 页展示实验结果的图表。",
        "根据自动生成内容优化比赛讲述顺序。",
    ]
    return {
        "title": f"{report_type}：LabCopilot 科研进展汇总",
        "summary": summary,
        "outline": outline,
        "sections": sections,
        "action_items": action_items,
        "mode": "fallback",
    }


def create_report(progress: str, report_type: str, document_id: Optional[str]) -> dict[str, Any]:
    payload = store.load()
    related_analysis = next((item for item in payload["analyses"] if item.get("document_id") == document_id), None)
    fallback = report_fallback(progress, report_type, related_analysis)
    report = {
        "id": uuid4().hex,
        "document_id": document_id,
        "report_type": report_type,
        "progress": progress,
        "created_at": current_time(),
        "generated_by": "fallback",
        **fallback,
    }
    payload["reports"].insert(0, report)
    store.save(payload)
    return report


def source_records() -> list[dict[str, Any]]:
    payload = store.load()
    sources: list[dict[str, Any]] = []
    for document in payload["documents"]:
        sources.append(
            {
                "type": "文档",
                "title": document["title"],
                "content": document["text"],
                "reference_id": document["id"],
            }
        )
    for analysis in payload["analyses"]:
        sources.append(
            {
                "type": "文献解读",
                "title": analysis["title"],
                "content": " ".join(
                    [
                        analysis.get("summary", ""),
                        analysis.get("core_problem", ""),
                        " ".join(analysis.get("method_highlights", [])),
                    ]
                ),
                "reference_id": analysis["id"],
            }
        )
    for plan in payload["plans"]:
        sources.append(
            {
                "type": "实验规划",
                "title": plan["goal"],
                "content": " ".join(plan.get("metrics", []) + plan.get("risks", [])),
                "reference_id": plan["id"],
            }
        )
    for report in payload["reports"]:
        sources.append(
            {
                "type": report["report_type"],
                "title": report["title"],
                "content": " ".join(section["content"] for section in report.get("sections", [])),
                "reference_id": report["id"],
            }
        )
    return sources


def ask_knowledge_base(question: str) -> dict[str, Any]:
    tokens = set(token.lower() for token in top_keywords(question, limit=8) + re.findall(r"[A-Za-z]{2,}", question))
    ranked = []
    for source in source_records():
        content = source["content"]
        score = sum(1 for token in tokens if token and token in content.lower())
        if score > 0:
            ranked.append(
                {
                    **source,
                    "score": score,
                    "snippet": safe_excerpt(content, 180),
                }
            )

    ranked.sort(key=lambda item: item["score"], reverse=True)
    top_sources = ranked[:3]

    if top_sources:
        summary_bits = [f"{item['type']}《{item['title']}》提到：{item['snippet']}" for item in top_sources]
        answer = "根据当前知识库检索结果，" + "；".join(summary_bits) + "。建议优先查看首条来源，并结合实验日志继续追问细节。"
    else:
        answer = (
            "当前知识库里还没有与该问题高度匹配的条目。"
            "你可以先上传论文或补充实验进展，系统会自动把新资料纳入后续问答。"
        )

    payload = store.load()
    log = {
        "id": uuid4().hex,
        "question": question,
        "answer": answer,
        "sources": top_sources,
        "created_at": current_time(),
    }
    payload["qa_logs"].insert(0, log)
    store.save(payload)
    return log


def dashboard_summary() -> dict[str, Any]:
    payload = store.load()
    recent_documents = payload["documents"][:5]
    return {
        "stats": [
            {"label": "知识文档", "value": len(payload["documents"]), "hint": "含演示种子与用户上传材料"},
            {"label": "文献解读", "value": len(payload["analyses"]), "hint": "支持论文摘要与方法亮点抽取"},
            {"label": "实验规划", "value": len(payload["plans"]), "hint": "自动拆解阶段、指标与风险"},
            {"label": "汇报草稿", "value": len(payload["reports"]), "hint": "支持组会、周报与月报"},
        ],
        "recent_documents": recent_documents,
        "latest_analysis": payload["analyses"][0] if payload["analyses"] else None,
        "latest_plan": payload["plans"][0] if payload["plans"] else None,
        "latest_report": payload["reports"][0] if payload["reports"] else None,
        "knowledge_count": len(source_records()),
        "demo_script": [
            "第一步：上传论文或演示 PDF，展示自动提取文本与摘要。",
            "第二步：一键生成实验规划，说明阶段目标、baseline 和风险。",
            "第三步：输入本周进展，自动输出组会提纲。",
            "第四步：在知识库页面提问，展示来源可追溯问答。",
        ],
    }
