"""Critical path method using forward and backward passes over a task graph."""
from graphlib import CycleError, TopologicalSorter


def analyze(rows, limit):
    tasks = {r["id"]: r for r in rows}
    graph = {key: set(task["after"].split()) for key, task in tasks.items()}
    if any(parents - tasks.keys() for parents in graph.values()):
        raise ValueError("Unknown predecessor.")
    try:
        order = list(TopologicalSorter(graph).static_order())
    except CycleError as error:
        raise ValueError("Cyclic dependency.") from error
    earliest, finish = {}, {}
    for key in order:
        earliest[key] = max((finish[parent] for parent in graph[key]), default=0)
        finish[key] = earliest[key] + tasks[key]["days"]
    duration = max(finish.values())
    latest = dict.fromkeys(order, duration)
    for key in reversed(order):
        for parent in graph[key]:
            latest[parent] = min(latest[parent], latest[key] - tasks[key]["days"])
    details = [dict(task=key, start=earliest[key], finish=finish[key], slack=latest[key]-finish[key])
               for key in order]
    critical = ", ".join(row["task"] for row in details if not row["slack"])
    return dict(metric=duration, unit="days", details=details,
                summary=f"Critical tasks: {critical}. Deadline margin: {limit - duration} days.")
