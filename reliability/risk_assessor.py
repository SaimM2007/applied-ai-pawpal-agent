from dataclasses import dataclass

@dataclass
class RiskReport:
    risk_level: str
    risk_score: int
    reasons: list
    should_autofix: bool

def assess_risk(task, suggestion: str) -> RiskReport:
    risk_score = 0
    reasons = []

    if task.task_type == "medication":
        risk_score += 5
        reasons.append("Medication tasks require human approval before rescheduling.")

    if task.task_type == "appointment":
        risk_score += 4
        reasons.append("Appointments may involve external commitments.")

    if task.priority <= 2:
        risk_score += 3
        reasons.append(f"Task is high priority (P{task.priority}) — moving it may cause issues.")

    if task.is_recurring:
        risk_score += 1
        reasons.append("Recurring task — change will affect future occurrences.")

    if risk_score >= 5:
        risk_level = "high"
        should_autofix = False
    elif risk_score >= 3:
        risk_level = "medium"
        should_autofix = False
    else:
        risk_level = "low"
        should_autofix = True

    return RiskReport(
        risk_level=risk_level,
        risk_score=risk_score,
        reasons=reasons,
        should_autofix=should_autofix
    )