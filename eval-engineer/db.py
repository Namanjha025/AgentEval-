"""
SQLite Database for Eval Engineer
"""

import sqlite3
from pathlib import Path
from datetime import datetime
from typing import Optional

DB_PATH = Path(__file__).parent / "data" / "eval_engineer.db"


def get_connection():
    """Get database connection."""
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # Return rows as dicts
    return conn


def init_db():
    """Initialize database tables."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS agents (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL,
            endpoint_url TEXT NOT NULL,
            description TEXT,
            eval_instructions TEXT,
            created_at TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS modules (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            agent_id INTEGER NOT NULL,
            test_plan_id INTEGER,
            plan_module_id INTEGER,
            title TEXT NOT NULL,
            description TEXT,
            grading_criteria TEXT,
            created_at TEXT NOT NULL,
            FOREIGN KEY (agent_id) REFERENCES agents(id),
            FOREIGN KEY (test_plan_id) REFERENCES test_plans(id),
            FOREIGN KEY (plan_module_id) REFERENCES plan_modules(id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS test_cases (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            module_id INTEGER NOT NULL,
            input TEXT NOT NULL,
            expected_behavior TEXT NOT NULL,
            created_at TEXT NOT NULL,
            FOREIGN KEY (module_id) REFERENCES modules(id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS submissions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            test_case_id INTEGER NOT NULL,
            input TEXT NOT NULL,
            expected_behavior TEXT NOT NULL,
            actual_output TEXT,
            trace_id TEXT,
            trace_details TEXT,
            created_at TEXT NOT NULL,
            FOREIGN KEY (test_case_id) REFERENCES test_cases(id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS grades (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            submission_id INTEGER NOT NULL,
            result TEXT NOT NULL,
            feedback TEXT,
            created_at TEXT NOT NULL,
            FOREIGN KEY (submission_id) REFERENCES submissions(id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS jobs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS test_plans (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            job_id INTEGER NOT NULL,
            agent_id INTEGER NOT NULL,
            name TEXT NOT NULL,
            created_at TEXT NOT NULL,
            FOREIGN KEY (job_id) REFERENCES jobs(id),
            FOREIGN KEY (agent_id) REFERENCES agents(id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS plan_modules (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            test_plan_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            description TEXT,
            grading_criteria TEXT,
            sort_order INTEGER NOT NULL DEFAULT 0,
            created_at TEXT NOT NULL,
            FOREIGN KEY (test_plan_id) REFERENCES test_plans(id)
        )
    """)

    conn.commit()
    conn.close()


def register_agent(name: str, endpoint_url: str, description: str, eval_instructions: str) -> dict:
    """
    Register a new agent.

    Returns:
        Dict with agent_id and registration info
    """
    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            INSERT INTO agents (name, endpoint_url, description, eval_instructions, created_at)
            VALUES (?, ?, ?, ?, ?)
        """, (name, endpoint_url, description, eval_instructions, datetime.now().isoformat()))

        conn.commit()
        agent_id = cursor.lastrowid

        return {
            "agent_id": agent_id,
            "name": name,
            "endpoint_url": endpoint_url,
            "created_at": datetime.now().isoformat()
        }
    except sqlite3.IntegrityError:
        raise ValueError(f"Agent '{name}' already exists")
    finally:
        conn.close()


def get_agent(name: str) -> dict:
    """Get agent by name."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM agents WHERE name = ?", (name,))
    row = cursor.fetchone()
    conn.close()

    if row:
        return dict(row)
    return None


def get_agent_by_id(agent_id: int) -> dict:
    """Get agent by ID."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM agents WHERE id = ?", (agent_id,))
    row = cursor.fetchone()
    conn.close()

    if row:
        return dict(row)
    return None


def list_agents() -> list:
    """List all registered agents."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT id, name, endpoint_url, created_at FROM agents")
    rows = cursor.fetchall()
    conn.close()

    return [dict(row) for row in rows]


# ============================================================
# JOB (JOB DESCRIPTION) FUNCTIONS
# ============================================================

def create_job(title: str, description: str) -> dict:
    """Create a job description (from the boss)."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO jobs (title, description, created_at)
        VALUES (?, ?, ?)
    """, (title, description, datetime.now().isoformat()))
    conn.commit()
    job_id = cursor.lastrowid
    conn.close()
    return {"job_id": job_id, "title": title, "description": description}


def get_job(job_id: int) -> Optional[dict]:
    """Get job by ID."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM jobs WHERE id = ?", (job_id,))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None


def list_jobs() -> list:
    """List all jobs."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM jobs ORDER BY created_at DESC")
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


# ============================================================
# TEST PLAN FUNCTIONS
# ============================================================

def create_test_plan(job_id: int, agent_id: int, name: str) -> dict:
    """Create a test plan (eval plan) for evaluating an agent against a job."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO test_plans (job_id, agent_id, name, created_at)
        VALUES (?, ?, ?, ?)
    """, (job_id, agent_id, name, datetime.now().isoformat()))
    conn.commit()
    plan_id = cursor.lastrowid
    conn.close()
    return {"test_plan_id": plan_id, "job_id": job_id, "agent_id": agent_id, "name": name}


def get_test_plan(plan_id: int) -> Optional[dict]:
    """Get test plan by ID."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM test_plans WHERE id = ?", (plan_id,))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None


def list_test_plans(agent_id: Optional[int] = None, job_id: Optional[int] = None) -> list:
    """List test plans, optionally by agent or job."""
    conn = get_connection()
    cursor = conn.cursor()
    if agent_id is not None:
        cursor.execute("SELECT * FROM test_plans WHERE agent_id = ? ORDER BY created_at DESC", (agent_id,))
    elif job_id is not None:
        cursor.execute("SELECT * FROM test_plans WHERE job_id = ? ORDER BY created_at DESC", (job_id,))
    else:
        cursor.execute("SELECT * FROM test_plans ORDER BY created_at DESC")
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def add_plan_module(test_plan_id: int, title: str, description: str = "", grading_criteria: str = "", sort_order: int = 0) -> dict:
    """Add a module spec to a test plan (blueprint for a module)."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO plan_modules (test_plan_id, title, description, grading_criteria, sort_order, created_at)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (test_plan_id, title, description, grading_criteria, sort_order, datetime.now().isoformat()))
    conn.commit()
    pm_id = cursor.lastrowid
    conn.close()
    return {"plan_module_id": pm_id, "test_plan_id": test_plan_id, "title": title, "description": description, "grading_criteria": grading_criteria}


def list_plan_modules(test_plan_id: int) -> list:
    """List all module specs in a test plan."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM plan_modules WHERE test_plan_id = ? ORDER BY sort_order, id",
        (test_plan_id,),
    )
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def instantiate_plan(test_plan_id: int) -> dict:
    """Create real modules under the plan's agent from plan_modules. Returns created module ids."""
    plan = get_test_plan(test_plan_id)
    if not plan:
        return {"error": "Test plan not found", "created_module_ids": []}
    agent_id = plan["agent_id"]
    specs = list_plan_modules(test_plan_id)
    created = []
    for spec in specs:
        m = create_module(
            agent_id,
            spec["title"],
            spec.get("description") or "",
            grading_criteria=spec.get("grading_criteria") or "",
            test_plan_id=test_plan_id,
            plan_module_id=spec["id"],
        )
        created.append(m["module_id"])
    return {"test_plan_id": test_plan_id, "agent_id": agent_id, "created_module_ids": created}


# ============================================================
# MODULE FUNCTIONS
# ============================================================

def create_module(
    agent_id: int,
    title: str,
    description: str,
    grading_criteria: str = "",
    test_plan_id: Optional[int] = None,
    plan_module_id: Optional[int] = None,
) -> dict:
    """Create a new module for an agent, optionally linked to a test plan."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO modules (agent_id, test_plan_id, plan_module_id, title, description, grading_criteria, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (agent_id, test_plan_id, plan_module_id, title, description, grading_criteria, datetime.now().isoformat()))

    conn.commit()
    module_id = cursor.lastrowid
    conn.close()

    return {
        "module_id": module_id,
        "agent_id": agent_id,
        "test_plan_id": test_plan_id,
        "plan_module_id": plan_module_id,
        "title": title,
        "description": description,
        "grading_criteria": grading_criteria,
    }


def get_module(module_id: int) -> dict:
    """Get module by ID."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM modules WHERE id = ?", (module_id,))
    row = cursor.fetchone()
    conn.close()

    if row:
        return dict(row)
    return None


def list_modules(agent_id: int) -> list:
    """List all modules for an agent."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM modules WHERE agent_id = ?", (agent_id,))
    rows = cursor.fetchall()
    conn.close()

    return [dict(row) for row in rows]


# ============================================================
# TEST CASE FUNCTIONS
# ============================================================

def create_test_case(module_id: int, input_text: str, expected_behavior: str) -> dict:
    """Create a new test case in a module."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO test_cases (module_id, input, expected_behavior, created_at)
        VALUES (?, ?, ?, ?)
    """, (module_id, input_text, expected_behavior, datetime.now().isoformat()))

    conn.commit()
    test_id = cursor.lastrowid
    conn.close()

    return {
        "test_id": test_id,
        "module_id": module_id,
        "input": input_text,
        "expected_behavior": expected_behavior
    }


def get_test_case(test_id: int) -> dict:
    """Get test case by ID."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM test_cases WHERE id = ?", (test_id,))
    row = cursor.fetchone()
    conn.close()

    if row:
        return dict(row)
    return None


def list_test_cases(module_id: int) -> list:
    """List all test cases in a module."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM test_cases WHERE module_id = ?", (module_id,))
    rows = cursor.fetchall()
    conn.close()

    return [dict(row) for row in rows]


def list_all_test_cases_for_agent(agent_id: int) -> list:
    """List all test cases across all modules for an agent."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT tc.*, m.title as module_title
        FROM test_cases tc
        JOIN modules m ON tc.module_id = m.id
        WHERE m.agent_id = ?
    """, (agent_id,))
    rows = cursor.fetchall()
    conn.close()

    return [dict(row) for row in rows]


# ============================================================
# SUBMISSION FUNCTIONS
# ============================================================

def create_submission(
    test_case_id: int,
    input_text: str,
    expected_behavior: str,
    actual_output: str,
    trace_id: str,
    trace_details: str
) -> dict:
    """Create a new submission (test run result)."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO submissions (test_case_id, input, expected_behavior, actual_output, trace_id, trace_details, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (test_case_id, input_text, expected_behavior, actual_output, trace_id, trace_details, datetime.now().isoformat()))

    conn.commit()
    submission_id = cursor.lastrowid
    conn.close()

    return {
        "submission_id": submission_id,
        "test_case_id": test_case_id,
        "input": input_text,
        "expected_behavior": expected_behavior,
        "actual_output": actual_output,
        "trace_id": trace_id
    }


def get_submission(submission_id: int) -> dict:
    """Get submission by ID."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM submissions WHERE id = ?", (submission_id,))
    row = cursor.fetchone()
    conn.close()

    if row:
        return dict(row)
    return None


def list_submissions_for_test(test_case_id: int) -> list:
    """List all submissions for a test case."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM submissions WHERE test_case_id = ?", (test_case_id,))
    rows = cursor.fetchall()
    conn.close()

    return [dict(row) for row in rows]


def list_submissions_for_agent(agent_id: int) -> list:
    """List all submissions for an agent (across all modules and test cases)."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT s.*, tc.input as test_input, m.title as module_title
        FROM submissions s
        JOIN test_cases tc ON s.test_case_id = tc.id
        JOIN modules m ON tc.module_id = m.id
        WHERE m.agent_id = ?
        ORDER BY s.created_at DESC
    """, (agent_id,))
    rows = cursor.fetchall()
    conn.close()

    return [dict(row) for row in rows]


def get_agent_for_test_case(test_case_id: int) -> dict:
    """Get the agent associated with a test case (traverse test_case → module → agent)."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT a.*
        FROM agents a
        JOIN modules m ON m.agent_id = a.id
        JOIN test_cases tc ON tc.module_id = m.id
        WHERE tc.id = ?
    """, (test_case_id,))
    row = cursor.fetchone()
    conn.close()

    if row:
        return dict(row)
    return None


# ============================================================
# GRADE FUNCTIONS
# ============================================================

def create_grade(submission_id: int, result: str, feedback: str) -> dict:
    """Create a grade for a submission."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO grades (submission_id, result, feedback, created_at)
        VALUES (?, ?, ?, ?)
    """, (submission_id, result, feedback, datetime.now().isoformat()))

    conn.commit()
    grade_id = cursor.lastrowid
    conn.close()

    return {
        "grade_id": grade_id,
        "submission_id": submission_id,
        "result": result,
        "feedback": feedback
    }


def get_grade(grade_id: int) -> dict:
    """Get grade by ID."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM grades WHERE id = ?", (grade_id,))
    row = cursor.fetchone()
    conn.close()

    if row:
        return dict(row)
    return None


def get_latest_grade_for_submission(submission_id: int) -> dict:
    """Get the most recent grade for a submission."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT * FROM grades
        WHERE submission_id = ?
        ORDER BY created_at DESC
        LIMIT 1
    """, (submission_id,))
    row = cursor.fetchone()
    conn.close()

    if row:
        return dict(row)
    return None


def list_grades_for_submission(submission_id: int) -> list:
    """List all grades for a submission (history)."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT * FROM grades
        WHERE submission_id = ?
        ORDER BY created_at DESC
    """, (submission_id,))
    rows = cursor.fetchall()
    conn.close()

    return [dict(row) for row in rows]


def list_grades_for_agent(agent_id: int) -> list:
    """List all grades for an agent with submission and test info."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT g.*, s.input, s.actual_output, s.expected_behavior,
               tc.id as test_case_id, m.title as module_title
        FROM grades g
        JOIN submissions s ON g.submission_id = s.id
        JOIN test_cases tc ON s.test_case_id = tc.id
        JOIN modules m ON tc.module_id = m.id
        WHERE m.agent_id = ?
        ORDER BY g.created_at DESC
    """, (agent_id,))
    rows = cursor.fetchall()
    conn.close()

    return [dict(row) for row in rows]


def get_agent_grade_summary(agent_id: int) -> dict:
    """Get pass/fail summary for an agent."""
    conn = get_connection()
    cursor = conn.cursor()

    # Get latest grade for each submission
    cursor.execute("""
        SELECT g.result, COUNT(*) as count
        FROM grades g
        JOIN (
            SELECT submission_id, MAX(created_at) as max_created
            FROM grades
            GROUP BY submission_id
        ) latest ON g.submission_id = latest.submission_id AND g.created_at = latest.max_created
        JOIN submissions s ON g.submission_id = s.id
        JOIN test_cases tc ON s.test_case_id = tc.id
        JOIN modules m ON tc.module_id = m.id
        WHERE m.agent_id = ?
        GROUP BY g.result
    """, (agent_id,))
    rows = cursor.fetchall()
    conn.close()

    summary = {"pass": 0, "fail": 0}
    for row in rows:
        if row['result'] in summary:
            summary[row['result']] = row['count']

    total = summary['pass'] + summary['fail']
    summary['total'] = total
    summary['pass_rate'] = round(summary['pass'] / total * 100, 1) if total > 0 else 0

    return summary


# ============================================================
# REPORT FUNCTIONS
# ============================================================

def get_module_report(module_id: int) -> dict:
    """Get detailed report for a module."""
    conn = get_connection()
    cursor = conn.cursor()

    # Get module info
    cursor.execute("SELECT * FROM modules WHERE id = ?", (module_id,))
    module = dict(cursor.fetchone())

    # Get all test cases with latest grades
    cursor.execute("""
        SELECT tc.id as test_case_id, tc.input, tc.expected_behavior,
               s.id as submission_id, s.actual_output, s.trace_details,
               g.result, g.feedback, g.created_at as graded_at
        FROM test_cases tc
        LEFT JOIN submissions s ON s.test_case_id = tc.id
        LEFT JOIN (
            SELECT submission_id, result, feedback, created_at,
                   ROW_NUMBER() OVER (PARTITION BY submission_id ORDER BY created_at DESC) as rn
            FROM grades
        ) g ON g.submission_id = s.id AND g.rn = 1
        WHERE tc.module_id = ?
        ORDER BY tc.id
    """, (module_id,))
    rows = cursor.fetchall()
    conn.close()

    tests = []
    passed = 0
    failed = 0
    not_graded = 0

    for row in rows:
        row_dict = dict(row)
        tests.append(row_dict)
        if row_dict['result'] == 'pass':
            passed += 1
        elif row_dict['result'] == 'fail':
            failed += 1
        else:
            not_graded += 1

    total = passed + failed
    pass_rate = round(passed / total * 100, 1) if total > 0 else 0

    return {
        "module": module,
        "summary": {
            "passed": passed,
            "failed": failed,
            "not_graded": not_graded,
            "total_graded": total,
            "pass_rate": pass_rate
        },
        "tests": tests
    }


def get_agent_report(agent_id: int) -> dict:
    """Get comprehensive report for an agent."""
    conn = get_connection()
    cursor = conn.cursor()

    # Get agent info
    cursor.execute("SELECT * FROM agents WHERE id = ?", (agent_id,))
    agent_row = cursor.fetchone()
    if not agent_row:
        conn.close()
        return None
    agent = dict(agent_row)

    # Get all modules
    cursor.execute("SELECT * FROM modules WHERE agent_id = ?", (agent_id,))
    modules = [dict(row) for row in cursor.fetchall()]

    # Get all test results with grades
    cursor.execute("""
        SELECT m.id as module_id, m.title as module_title,
               tc.id as test_case_id, tc.input, tc.expected_behavior,
               s.id as submission_id, s.actual_output,
               g.result, g.feedback
        FROM modules m
        LEFT JOIN test_cases tc ON tc.module_id = m.id
        LEFT JOIN submissions s ON s.test_case_id = tc.id
        LEFT JOIN (
            SELECT submission_id, result, feedback,
                   ROW_NUMBER() OVER (PARTITION BY submission_id ORDER BY created_at DESC) as rn
            FROM grades
        ) g ON g.submission_id = s.id AND g.rn = 1
        WHERE m.agent_id = ?
        ORDER BY m.id, tc.id
    """, (agent_id,))
    all_results = [dict(row) for row in cursor.fetchall()]
    conn.close()

    # Aggregate stats
    total_passed = 0
    total_failed = 0
    total_not_graded = 0
    failed_tests = []
    passed_tests = []

    module_stats = {}
    for row in all_results:
        mid = row['module_id']
        if mid not in module_stats:
            module_stats[mid] = {"title": row['module_title'], "passed": 0, "failed": 0, "not_graded": 0}

        if row['result'] == 'pass':
            total_passed += 1
            module_stats[mid]['passed'] += 1
            passed_tests.append(row)
        elif row['result'] == 'fail':
            total_failed += 1
            module_stats[mid]['failed'] += 1
            failed_tests.append(row)
        elif row['test_case_id']:  # Has test case but not graded
            total_not_graded += 1
            module_stats[mid]['not_graded'] += 1

    total_graded = total_passed + total_failed
    overall_pass_rate = round(total_passed / total_graded * 100, 1) if total_graded > 0 else 0

    return {
        "agent": {
            "id": agent['id'],
            "name": agent['name'],
            "description": agent['description']
        },
        "overall_summary": {
            "total_modules": len(modules),
            "total_tests": total_graded + total_not_graded,
            "total_graded": total_graded,
            "passed": total_passed,
            "failed": total_failed,
            "not_graded": total_not_graded,
            "pass_rate": overall_pass_rate
        },
        "module_breakdown": list(module_stats.values()),
        "failed_tests": failed_tests,
        "passed_tests": passed_tests
    }


# Initialize DB on import
init_db()
