"""DAG 工作流引擎核心"""

from __future__ import annotations
from dataclasses import dataclass, field
from enum import Enum
from typing import Callable, Optional
from collections import defaultdict, deque


class TaskStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"
    SKIPPED = "skipped"


class ModelType(str, Enum):
    GLM5 = "glm5.1"
    DEEPSEEK = "deepseek"
    KIMI = "kimi2.5"


@dataclass
class TaskNode:
    id: str
    name: str
    prompt: str
    model: ModelType = ModelType.GLM5
    dependencies: list[str] = field(default_factory=list)
    retry_count: int = 3
    timeout: int = 60
    status: TaskStatus = TaskStatus.PENDING
    result: Optional[str] = None
    error: Optional[str] = None


class WorkflowDAG:
    """有向无环图工作流"""

    def __init__(self):
        self._nodes: dict[str, TaskNode] = {}
        self._edges: dict[str, list[str]] = defaultdict(list)
        self._reverse_edges: dict[str, list[str]] = defaultdict(list)

    def add_task(self, task: TaskNode) -> None:
        self._nodes[task.id] = task
        for dep in task.dependencies:
            self._edges[dep].append(task.id)
            self._reverse_edges[task.id].append(dep)

    def topological_sort(self) -> list[str]:
        in_degree = {nid: 0 for nid in self._nodes}
        for nid in self._nodes:
            for child in self._edges[nid]:
                in_degree[child] += 1

        queue = deque([nid for nid, deg in in_degree.items() if deg == 0])
        order = []
        while queue:
            node = queue.popleft()
            order.append(node)
            for child in self._edges[node]:
                in_degree[child] -= 1
                if in_degree[child] == 0:
                    queue.append(child)

        if len(order) != len(self._nodes):
            raise ValueError("检测到循环依赖")
        return order

    def get_ready_tasks(self, completed: set[str]) -> list[TaskNode]:
        ready = []
        for node in self._nodes.values():
            if node.id in completed or node.status != TaskStatus.PENDING:
                continue
            if all(dep in completed for dep in node.dependencies):
                ready.append(node)
        return ready

    @property
    def nodes(self):
        return self._nodes
