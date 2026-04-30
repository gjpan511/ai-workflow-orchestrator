# AI Workflow Orchestrator

基于多模型调度的智能工作流编排引擎，支持 Claude Code 和 OpenCode 的自动化任务链编排。

## 核心功能

- **DAG 工作流引擎**：有向无环图驱动，支持复杂任务依赖关系
- **多模型智能调度**：根据任务类型自动选择最优模型（GLM5.1/Kimi2.5/DeepSeek）
- **失败自动重试**：指数退避重试机制，支持断点续跑
- **实时进度追踪**：终端可视化展示工作流执行状态

## 架构

```
任务定义 → DAG 解析 → 拓扑排序 → 并行调度 → 结果聚合
              ↓            ↓
         依赖检查     模型选择策略
              ↓            ↓
         静态分析     GLM5.1(生成)
                     DeepSeek(推理)
                     Kimi2.5(总结)
```

## 快速开始

```bash
pip install -r requirements.txt
python src/main.py run --workflow examples/code-review.yaml
```

## License

MIT
