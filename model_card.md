# Model Card — PawPal+ Agentic Scheduling Assistant

## System Overview
**Name:** PawPal+ Agentic Scheduling Assistant  
**Purpose:** A pet care scheduling system that detects conflicts in a pet owner's daily task schedule and uses an LLM agent to suggest fixes, score risk, and decide whether to apply changes automatically or ask the owner first.  
**Intended Users:** Pet owners managing multiple pets with overlapping daily care routines.

---

## Agentic Workflow
The system runs a 4-step loop every time the agent is triggered:

1. **Analyze** — Scans today's schedule using rule-based conflict detection (any two tasks within 15 minutes of each other).
2. **Suggest** — Sends the schedule and conflict summary to a Groq LLM (LLaMA 3.3 70B) and gets back a fix recommendation.
3. **Assess Risk** — The `risk_assessor.py` module scores the suggested change based on task type, priority, and recurrence.
4. **Decide** — Low-risk changes get approved automatically. High-risk changes (medication, appointments, P1 tasks) go to the owner for manual review.

---

## Inputs and Outputs

| Input | Output |
|-------|--------|
| Pet schedule with tasks (type, time, priority) | Agent trace showing each decision step |
| Detected conflicts between tasks | LLM suggestion formatted as TASK / SUGGESTION / REASON |
| Task metadata (type, priority, recurrence) | Risk report (level, score, reasons, auto-fix decision) |

### Sample Interactions

**Scenario 1: Low-risk conflict (walk tasks)**
- Input: Two walk tasks both at 8:00 AM, priority P3
- LLM Suggestion: Move one walk to 8:30 AM
- Risk Level: LOW — auto-fix approved

**Scenario 2: High-risk conflict (medication)**
- Input: Medication and walk both at 8:00 AM, medication is P1
- LLM Suggestion: Move medication to 8:30 AM
- Risk Level: HIGH — deferred to human approval

**Scenario 3: No conflicts**
- Input: Walk at 8:00 AM, feed at 1:00 PM, medication at 8:00 PM
- Output: No conflicts detected, schedule looks good

---

## Reliability and Safety Rules

### Rule 1: Medication = Always High Risk (score +5)
Medication tasks are never auto-rescheduled because wrong timing can hurt the pet. One limitation is that a simple vitamin gets flagged the same as a critical prescription drug.

### Rule 2: High Priority = Elevated Risk (score +3 for P1-P2)
High priority tasks are assumed to have real urgency or external dependencies. One gap here is that a P1 grooming task gets treated the same as a P1 vet visit even though they are very different in practice.

### Rule 3: Appointments = High Risk (score +4)
Appointments often involve other people (vets, groomers) so auto-rescheduling them makes no sense. The agent always defers these to the owner.

---

## Observed Failure Modes

1. **Duplicate task conflicts:** When the same task gets added multiple times during testing, the agent detects far more conflicts than actually exist. The LLM identifies the duplicates correctly but the inflated conflict count clutters the trace output.

2. **LLM suggestion mismatch:** The LLM sometimes returns a task title that does not exactly match anything in the system. When that happens the risk assessor falls back to the first conflicting task instead of the right one, which can produce a slightly off risk score.

---

## Heuristic vs LLM Comparison

| Aspect | Heuristic (conflict detection) | LLM (suggestion generation) |
|--------|-------------------------------|----------------------------|
| Speed | Instant | 1-2 seconds |
| Accuracy | Catches all overlapping tasks exactly | Depends on how clear the prompt is |
| Explainability | Rule-based and easy to trace | Natural language but harder to verify |
| Failure mode | Over-detects when tasks repeat | Sometimes suggests vague or unmatchable fixes |

---

## Human-in-the-Loop Triggers
The agent asks the owner before acting when:
- Task type is `medication` or `appointment`
- Task priority is P1 or P2
- Risk score is 3 or higher

The Streamlit UI shows an approve/reject button so the owner makes the final call.

---

## Limitations and Biases
- All medications are treated equally regardless of actual clinical importance.
- The LLM has no memory between sessions and cannot learn from past decisions.
- Conflict detection is time-point based only. A 2-hour vet appointment and a 30-minute walk that overlap in duration would not get flagged unless they share the exact same start time window.
- Suggestions are English-only and assume a standard daily schedule format.

## Potential Misuse
- A user could set a medication task to low priority to trick the system into auto-approving a reschedule.
- To prevent this, medication and appointment task types always trigger human review no matter what the priority is set to.

---

## AI Collaboration Reflection
- **Helpful suggestion:** The AI recommended using `timedelta` for recurring task generation which was much cleaner than doing manual date math.
- **Flawed suggestion:** The AI initially recommended `gemini-1.5-flash` as the model name which was already deprecated and threw a 404 error. Had to figure out the correct model name manually.

---

## Future Improvements
- Add duration-based conflict detection instead of just start-time matching.
- Let the owner's approve/reject decisions feed back into future risk scoring.
- Add confidence scoring so the LLM can flag when it is unsure about a suggestion.
- Support multiple languages for international users.