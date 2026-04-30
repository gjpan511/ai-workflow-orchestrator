"""多模型调度器"""

import os
from openai import OpenAI
from dotenv import load_dotenv
from . import TaskNode, ModelType

load_dotenv()


class ModelScheduler:
    """根据任务类型自动选择最优模型"""

    MODEL_CONFIGS = {
        ModelType.GLM5: {
            "base_url": "https://open.bigmodel.cn/api/paas/v4",
            "api_key_env": "GLM_API_KEY",
            "model": "glm-5.1",
        },
        ModelType.DEEPSEEK: {
            "base_url": "https://api.deepseek.com/v1",
            "api_key_env": "DEEPSEEK_API_KEY",
            "model": "deepseek-chat",
        },
        ModelType.KIMI: {
            "base_url": "https://api.moonshot.cn/v1",
            "api_key_env": "KIMI_API_KEY",
            "model": "moonshot-v1-128k",
        },
    }

    def __init__(self):
        self._clients: dict[ModelType, OpenAI] = {}
        for model_type, config in self.MODEL_CONFIGS.items():
            api_key = os.getenv(config["api_key_env"])
            if api_key:
                self._clients[model_type] = OpenAI(
                    base_url=config["base_url"], api_key=api_key
                )

    def execute(self, task: TaskNode) -> str:
        client = self._clients.get(task.model)
        if not client:
            return f"[{task.model.value} 未配置] 模拟执行: {task.name}"

        config = self.MODEL_CONFIGS[task.model]
        response = client.chat.completions.create(
            model=config["model"],
            messages=[
                {"role": "system", "content": "你是 AI 工作流执行节点。"},
                {"role": "user", "content": task.prompt},
            ],
            temperature=0.3,
            timeout=task.timeout,
        )
        return response.choices[0].message.content

    def execute_with_retry(self, task: TaskNode) -> str:
        last_error = None
        for attempt in range(task.retry_count):
            try:
                return self.execute(task)
            except Exception as e:
                last_error = str(e)
                if attempt < task.retry_count - 1:
                    import time
                    time.sleep(2 ** attempt)
        raise RuntimeError(f"任务 {task.id} 重试 {task.retry_count} 次后失败: {last_error}")


class WorkflowExecutor:
    """工作流执行器"""

    def __init__(self, dag, scheduler: ModelScheduler):
        self.dag = dag
        self.scheduler = scheduler

    def run(self) -> dict[str, str]:
        order = self.dag.topological_sort()
        results: dict[str, str] = {}

        for task_id in order:
            task = self.dag.nodes[task_id]

            dep_results = {dep: results[dep] for dep in task.dependencies if dep in results}
            if dep_results:
                context = "\n".join(f"[{k}]: {v[:200]}" for k, v in dep_results.items())
                task.prompt = f"前置任务结果:\n{context}\n\n当前任务: {task.prompt}"

            task.status = "running"
            try:
                task.result = self.scheduler.execute_with_retry(task)
                task.status = "success"
                results[task_id] = task.result
            except Exception as e:
                task.status = "failed"
                task.error = str(e)
                results[task_id] = f"FAILED: {e}"

        return results
