"""ALS-2026 orchestration with injected model and memory adapters."""
from dataclasses import dataclass
from typing import Callable, Any
import json

@dataclass
class Agent:
    model: Callable[[str, str], str]
    retrieve: Callable[[str], list]
    record: Callable[[dict], None]
    max_rounds: int = 3

    def run(self, task: str) -> dict:
        task = task.strip()
        if not task or not 1 <= self.max_rounds <= 5:
            raise ValueError("Invalid task or round limit")
        evidence = self.retrieve(task)
        def call(role, **data):
            return self.model(role, json.dumps(data, ensure_ascii=False))
        plan = call("PLANNING: propose a bounded plan", task=task, evidence=evidence)
        draft = call("ENGINE: solve using evidence; distinguish unknowns", task=task, plan=plan, evidence=evidence)
        for n in range(self.max_rounds):
            critique = call("RED TEAM: identify errors and unsupported claims", task=task, draft=draft, evidence=evidence)
            alternatives = call("EXPLORER: propose alternatives", task=task, draft=draft, evidence=evidence)
            raw = call("GOVERNANCE: return JSON with verdict ACCEPT or REVISE and reason", task=task, draft=draft, critique=critique, alternatives=alternatives, evidence=evidence)
            try:
                review = json.loads(raw)
                accepted = isinstance(review, dict) and review.get("verdict") == "ACCEPT" and bool(review.get("reason"))
            except (ValueError, TypeError):
                accepted = False
                review = {"verdict": "REVISE", "reason": "Invalid governance response"}
            if accepted:
                result = {"task": task, "answer": draft, "critique": critique, "alternatives": alternatives, "review": review, "rounds": n+1, "status": "ASSISTANT_SUMMARY"}
                self.record(result)
                return result
            if n+1 < self.max_rounds:
                draft = call("ENGINE: revise draft against critique", task=task, draft=draft, critique=critique, alternatives=alternatives, review=review, evidence=evidence)
        return {"task": task, "answer": draft, "review": review, "verdict": "REVISE", "rounds": self.max_rounds}
