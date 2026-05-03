# PawPal+ Agentic Scheduling Assistant

A smart pet care management system that uses an LLM-powered agent to detect scheduling conflicts, suggest fixes, and decide whether to act automatically or ask the owner first.

## Base Project

This project extends **PawPal+** from CodePath AI110 Module 2. The original system let pet owners register pets, schedule care tasks (walks, feeds, medications, appointments), and view a sorted daily schedule with conflict detection. It used Python OOP with a Streamlit UI and had a pytest suite covering 12 core behaviors.

## What's New

The original PawPal+ had no AI — just rule-based scheduling logic. This version adds a full agentic workflow on top of that foundation. The agent detects conflicts, calls an LLM for fix suggestions, scores how risky each suggestion is, and either auto-applies the fix or asks the owner to approve it. Every decision the agent makes is logged in a visible trace so the owner always knows what happened and why.

## System Architecture

![Architecture Diagram](assets/architecture.png)

The flow goes like this: the owner adds pets and tasks in the Streamlit UI, clicks Run Agent, and the agent takes over. It first scans the schedule for conflicts using rule-based logic, then calls the Groq LLM with the conflict summary to get a natural language fix suggestion, then runs that suggestion through the risk assessor to score how dangerous it is to apply automatically. Low-risk suggestions get auto-approved. High-risk ones (medication, appointments, P1 tasks) get sent back to the owner for manual approval.

## Setup

You need Python 3.10+ and a free Groq API key from https://console.groq.com.

```bash
git clone https://github.com/SaimM2007/applied-ai-pawpal-agent.git
cd applied-ai-pawpal-agent
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

Create a `.env` file in the root folder:
GROQ_API_KEY=your_groq_key_here

Run the app:

```bash
streamlit run app.py
```

Run the test harness:

```bash
python evaluate.py
```

Run the full pytest suite:

```bash
python -m pytest
```

## Sample Interactions

**Scenario 1: Low-risk conflict.** Two walk tasks at 8:00 AM, both P3. The agent detects the conflict, the LLM suggests moving one walk to 8:30 AM, the risk assessor scores it LOW, and the agent auto-approves the change.

**Scenario 2: High-risk conflict.** Medication at 8:00 AM and a walk at 8:00 AM, medication is P1. The agent detects the conflict, the LLM suggests rescheduling the medication, the risk assessor scores it HIGH (medication plus P1 puts the score at 8), and the agent defers to the owner for manual approval.

**Scenario 3: Clean schedule.** Walk at 7:00 AM, feed at 1:00 PM, medication at 8:00 PM. The agent finds no conflicts and returns "No conflicts detected. Schedule looks good!"

## Test Harness Results

Running `python evaluate.py` produces 8/8 tests passing across conflict detection, risk scoring, auto-fix decisions, sort order, and edge cases. The original pytest suite also has 12/12 tests passing covering sorting, recurrence, conflict detection, and empty pet edge cases.

## Design Decisions

Groq was chosen over Gemini because the free tier rate limits on Gemini hit quota after 2 calls during testing. Rule-based conflict detection was kept separate from the LLM because rules are faster, cheaper, and fully predictable — the LLM is only used for the part that needs natural language reasoning. Medication tasks always trigger human review regardless of priority because wrong medication timing can genuinely harm a pet and the safest default is always to ask. The main tradeoff is that conflict detection is time-point based only, so tasks that overlap in duration but not start time can slip through.

## Testing Summary

8/8 evaluation script tests passed and 12/12 pytest tests passed. The agent correctly deferred all medication and appointment tasks to human review and auto-approved low-priority walk and feed conflicts. The main issue found during testing was the LLM occasionally returning a task title that did not exactly match any task in the system, causing the risk assessor to fall back to the first conflicting task. This did not break the workflow but could produce a slightly off risk score in edge cases.

## Reflection

Building this taught me that agentic systems are less about making the AI smarter and more about designing good guardrails around it. The LLM suggestion step is actually the least reliable part of the whole pipeline. The rule-based conflict detector and risk assessor do most of the real work. The LLM adds natural language reasoning on top but needs strict output formatting and fallback logic to be trustworthy in a real system.

## Demo Walkthrough

[[Demo video link (Loom Recording)](https://www.loom.com/share/d23b0bcba54b460ca5924752a40aeb2d)]

## Repo Structure
applied-ai-pawpal-agent/
├── app.py
├── pawpal_agent.py
├── pawpal_system.py
├── evaluate.py
├── reliability/
│   └── risk_assessor.py
├── tests/
│   └── test_pawpal.py
├── assets/
│   └── architecture.png
├── model_card.md
├── requirements.txt
└── README.md