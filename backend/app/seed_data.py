SEED_DOCUMENTS = [
    {
        "title": "TopoHER: 层次化目标条件强化学习与拓扑奖励塑形",
        "filename": "topoher_demo.pdf",
        "source_type": "seed",
        "content_type": "application/pdf",
        "text": (
            "TopoHER 面向长时程导航任务，关注稀疏奖励导致的探索困难。"
            "论文提出基于拓扑连通关系的层次化目标条件强化学习框架，通过高层子目标规划与低层控制协同，"
            "提升样本效率和成功率。实验在多地图导航环境中比较了 sparse reward、dense reward 与 topology-aware reward。"
            "结果表明拓扑奖励能够显著改善探索质量，但环境构建、一致性评测和随机种子控制是复现关键。"
        ),
    },
    {
        "title": "Agentic RL for Dynamic Scientific Workflows",
        "filename": "agentic_workflow_demo.pdf",
        "source_type": "seed",
        "content_type": "application/pdf",
        "text": (
            "该工作讨论如何将 Agent 工作流用于科研过程管理，包括文献整理、实验追踪与汇报生成。"
            "系统通过结构化任务拆解、知识检索和自动总结，帮助研究生在有限时间内完成高频科研事务。"
            "论文强调多源资料归档、版本追踪与人机协作反馈闭环，并建议使用统一模板管理实验计划和阶段产出。"
        ),
    },
    {
        "title": "实验日志：Topo-PBRS 奖励函数设计讨论",
        "filename": "reward_log_demo.md",
        "source_type": "seed",
        "content_type": "text/markdown",
        "text": (
            "组内实验记录显示，Topo-PBRS 采用 region-level potential 表示不同空间区域的重要性。"
            "奖励设计不只依赖欧氏距离，还考虑房间连通关系、狭窄通道和目标可达性。"
            "在消融实验中，需要同时比较 dense reward、sparse reward、欧氏 shaping 和拓扑 shaping，"
            "并记录训练稳定性、成功率与跨地图泛化表现。"
        ),
    },
]
