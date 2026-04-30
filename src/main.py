"""AI Workflow Orchestrator 入口"""

import argparse
from . import WorkflowDAG, TaskNode, ModelType
from .scheduler import ModelScheduler, WorkflowExecutor


def main():
    parser = argparse.ArgumentParser(description="AI Workflow Orchestrator")
    parser.add_argument("command", choices=["run", "validate"])
    parser.add_argument("--workflow", help="工作流 YAML 文件路径")
    args = parser.parse_args()

    dag = WorkflowDAG()
    dag.add_task(TaskNode(id="t1", name="需求分析", prompt="分析以下需求并拆解为子任务", model=ModelType.DEEPSEEK))
    dag.add_task(TaskNode(id="t2", name="代码生成", prompt="根据分析结果生成代码", model=ModelType.GLM5, dependencies=["t1"]))
    dag.add_task(TaskNode(id="t3", name="测试生成", prompt="为生成的代码编写单元测试", model=ModelType.DEEPSEEK, dependencies=["t1"]))
    dag.add_task(TaskNode(id="t4", name="文档总结", prompt="总结整个流程并生成文档", model=ModelType.KIMI, dependencies=["t2", "t3"]))

    if args.command == "validate":
        order = dag.topological_sort()
        print(f"拓扑排序: {' -> '.join(order)}")
        print("工作流验证通过")
        return

    scheduler = ModelScheduler()
    executor = WorkflowExecutor(dag, scheduler)
    results = executor.run()

    for task_id, result in results.items():
        task = dag.nodes[task_id]
        print(f"\n[{task.status.value}] {task.name}:")
        print(f"  {result[:200]}...")


if __name__ == "__main__":
    main()
