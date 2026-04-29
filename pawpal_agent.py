import os
from groq import Groq
from dotenv import load_dotenv
from reliability.risk_assessor import assess_risk
from pawpal_system import Scheduler

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def build_schedule_summary(tasks) -> str:
    """Converts current schedule into a readable string for the LLM."""
    if not tasks:
        return "No tasks scheduled."
    lines = []
    for t in tasks:
        lines.append(
            f"- [{t.task_type}] {t.title} at {t.scheduled_time.strftime('%H:%M')} "
            f"(Priority: P{t.priority}, Recurring: {t.is_recurring})"
        )
    return "\n".join(lines)

def call_llm(schedule_summary: str, conflict_summary: str) -> str:
    """Calls Groq LLM to suggest a fix for detected conflicts."""
    prompt = f"""You are a smart pet care scheduling assistant.

Here is the current schedule:
{schedule_summary}

The following conflicts were detected:
{conflict_summary}

Suggest ONE specific fix to resolve the most critical conflict.
Be concise. Format your response as:
TASK: <task title>
SUGGESTION: <what to change>
REASON: <why this is the best fix>
"""
    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=200,
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        return f"ERROR: LLM call failed — {str(e)}"

def run_agent(scheduler: Scheduler, owner) -> list:
    """
    Main agentic loop:
    1. Detect conflicts
    2. Call LLM for suggestion
    3. Assess risk
    4. Auto-apply or defer to human
    """
    trace = []

    # Step 1: Analyze
    trace.append("🔍 STEP 1: Analyzing schedule for conflicts...")
    todays_tasks = scheduler.get_tasks_for_today()
    conflicts = scheduler.detect_conflicts(todays_tasks)

    if not conflicts:
        trace.append("✅ No conflicts detected. Schedule looks good!")
        return trace

    conflict_lines = []
    for t1, t2 in conflicts:
        conflict_lines.append(
            f"'{t1.title}' and '{t2.title}' both scheduled around "
            f"{t1.scheduled_time.strftime('%H:%M')}"
        )
    conflict_summary = "\n".join(conflict_lines)
    trace.append(f"⚠️ Found {len(conflicts)} conflict(s):\n{conflict_summary}")

    # Step 2: Call LLM
    trace.append("🤖 STEP 2: Calling LLM for suggestions...")
    schedule_summary = build_schedule_summary(todays_tasks)
    suggestion = call_llm(schedule_summary, conflict_summary)
    trace.append(f"💡 LLM suggests:\n{suggestion}")

    # Step 3: Risk Assessment
    trace.append("🛡️ STEP 3: Assessing risk of suggested change...")

    # Default to first conflicting task
    risky_task = conflicts[0][0]

    # Try to match suggestion to a specific task
    for t1, t2 in conflicts:
        if t1.title.lower() in suggestion.lower():
            risky_task = t1
            break
        if t2.title.lower() in suggestion.lower():
            risky_task = t2
            break

    report = assess_risk(risky_task, suggestion)
    trace.append(
        f"📊 Risk Report:\n"
        f"  Level: {report.risk_level.upper()}\n"
        f"  Score: {report.risk_score}\n"
        f"  Reasons: {', '.join(report.reasons) if report.reasons else 'None'}\n"
        f"  Auto-fix: {'Yes' if report.should_autofix else 'No — human approval needed'}"
    )

    # Step 4: Decide
    trace.append("⚖️ STEP 4: Making decision...")
    if report.should_autofix:
        trace.append("✅ DECISION: Low risk — change can be applied automatically.")
    else:
        trace.append("🚨 DECISION: Risk too high — human approval needed before applying.")

    return trace