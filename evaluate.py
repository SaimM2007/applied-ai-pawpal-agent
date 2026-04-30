"""
evaluate.py — Test Harness for PawPal+ Agentic System
Runs predefined scenarios and prints a pass/fail summary.
"""

from datetime import datetime, timedelta
from pawpal_system import Owner, Pet, Task, Scheduler
from reliability.risk_assessor import assess_risk

# ---------------------------------------------------------------------------
# Test Scenarios
# ---------------------------------------------------------------------------

def make_task(title, task_type, hour, priority, is_recurring=False):
    """Helper to create a task scheduled for today."""
    today = datetime.now().replace(minute=0, second=0, microsecond=0)
    return Task(
        title=title,
        task_type=task_type,
        scheduled_time=today.replace(hour=hour),
        priority=priority,
        is_recurring=is_recurring,
        recurrence_interval_days=1 if is_recurring else 0,
    )

results = []

def run_test(name, passed, expected, actual):
    status = "✅ PASS" if passed else "❌ FAIL"
    results.append(passed)
    print(f"{status} | {name}")
    print(f"       Expected: {expected}")
    print(f"       Actual:   {actual}")
    print()

# ---------------------------------------------------------------------------
# Test 1: No conflicts on clean schedule
# ---------------------------------------------------------------------------
owner1 = Owner(name="Alex", email="alex@test.com")
pet1 = Pet(name="Buddy", species="dog", breed="Lab", age=3)
owner1.add_pet(pet1)
pet1.add_task(make_task("Morning walk", "walk", 8, 2))
pet1.add_task(make_task("Afternoon feed", "feed", 13, 3))
scheduler1 = Scheduler(pets=owner1.pets)
tasks1 = scheduler1.get_tasks_for_today()
conflicts1 = scheduler1.detect_conflicts(tasks1)
run_test(
    "No conflicts on clean schedule",
    len(conflicts1) == 0,
    "0 conflicts",
    f"{len(conflicts1)} conflicts"
)

# ---------------------------------------------------------------------------
# Test 2: Conflict detected when tasks overlap
# ---------------------------------------------------------------------------
owner2 = Owner(name="Sam", email="sam@test.com")
pet2 = Pet(name="Luna", species="cat", breed="Siamese", age=2)
owner2.add_pet(pet2)
pet2.add_task(make_task("Morning walk", "walk", 8, 2))
pet2.add_task(make_task("Medication", "medication", 8, 1))
scheduler2 = Scheduler(pets=owner2.pets)
tasks2 = scheduler2.get_tasks_for_today()
conflicts2 = scheduler2.detect_conflicts(tasks2)
run_test(
    "Conflict detected when tasks overlap",
    len(conflicts2) >= 1,
    "at least 1 conflict",
    f"{len(conflicts2)} conflicts"
)

# ---------------------------------------------------------------------------
# Test 3: Medication task gets HIGH risk score
# ---------------------------------------------------------------------------
med_task = make_task("Evening meds", "medication", 20, 1)
med_task.pet_id = "test123"
report3 = assess_risk(med_task, "Move medication to 9pm")
run_test(
    "Medication task gets HIGH risk",
    report3.risk_level == "high",
    "high",
    report3.risk_level
)

# ---------------------------------------------------------------------------
# Test 4: Medication task should NOT auto-fix
# ---------------------------------------------------------------------------
run_test(
    "Medication task blocks auto-fix",
    report3.should_autofix == False,
    "False",
    str(report3.should_autofix)
)

# ---------------------------------------------------------------------------
# Test 5: Low priority walk task gets LOW risk
# ---------------------------------------------------------------------------
walk_task = make_task("Evening walk", "walk", 18, 4)
walk_task.pet_id = "test456"
report5 = assess_risk(walk_task, "Move walk to 6:30pm")
run_test(
    "Low priority walk gets LOW risk",
    report5.risk_level == "low",
    "low",
    report5.risk_level
)

# ---------------------------------------------------------------------------
# Test 6: Low risk task should auto-fix
# ---------------------------------------------------------------------------
run_test(
    "Low risk task allows auto-fix",
    report5.should_autofix == True,
    "True",
    str(report5.should_autofix)
)

# ---------------------------------------------------------------------------
# Test 7: Sort by time works correctly
# ---------------------------------------------------------------------------
owner3 = Owner(name="Jordan", email="jordan@test.com")
pet3 = Pet(name="Max", species="dog", breed="Poodle", age=5)
owner3.add_pet(pet3)
pet3.add_task(make_task("Late feed", "feed", 18, 3))
pet3.add_task(make_task("Morning walk", "walk", 7, 2))
pet3.add_task(make_task("Noon meds", "medication", 12, 1))
scheduler3 = Scheduler(pets=owner3.pets)
tasks3 = scheduler3.get_tasks_for_today()
sorted3 = scheduler3.sort_by_time(tasks3)
run_test(
    "Sort by time returns chronological order",
    sorted3[0].scheduled_time.hour < sorted3[-1].scheduled_time.hour,
    "first task earlier than last",
    f"first={sorted3[0].scheduled_time.hour}h last={sorted3[-1].scheduled_time.hour}h"
)

# ---------------------------------------------------------------------------
# Test 8: Appointment task gets HIGH risk
# ---------------------------------------------------------------------------
appt_task = make_task("Vet visit", "appointment", 10, 2)
appt_task.pet_id = "test789"
report8 = assess_risk(appt_task, "Move appointment to 11am")
run_test(
    "Appointment task gets HIGH risk",
    report8.risk_level == "high",
    "high",
    report8.risk_level
)

# ---------------------------------------------------------------------------
# Summary
# ---------------------------------------------------------------------------
passed = sum(results)
total = len(results)
print("=" * 50)
print(f"RESULTS: {passed}/{total} tests passed")
if passed == total:
    print("🎉 All tests passed!")
else:
    print(f"⚠️ {total - passed} test(s) failed.")
print("=" * 50)