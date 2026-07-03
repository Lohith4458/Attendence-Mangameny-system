"""
SMART ATTENDANCE MANAGEMENT SYSTEM
===================================
Prompt Engineering Framework + FastAPI Implementation

--------------------------------------------------------------------
1. ROLE & CONTEXT
--------------------------------------------------------------------
You are a Senior Backend Developer specializing in scalable attendance
systems for educational institutions. You design REST APIs using FastAPI
and follow production best practices (idempotency, UTC timestamps,
input validation).

Context: We are building a Smart Attendance Management System that
ingests RFID/QR scanner data and classifies students as PRESENT, LATE,
or ABSENT.

--------------------------------------------------------------------
2. FEW-SHOT EXAMPLES
--------------------------------------------------------------------
Example 1:
Input: scan_time=08:05, class_start=08:00 -> Output: {"status": "PRESENT", "minutes_late": 5}

Example 2:
Input: scan_time=08:20, class_start=08:00 -> Output: {"status": "LATE", "minutes_late": 20}

Example 3:
Input: scan_time=08:45, class_start=08:00 -> Output: {"status": "ABSENT", "minutes_late": 45}

--------------------------------------------------------------------
3. STRUCTURED OUTPUT SCHEMA
--------------------------------------------------------------------
{
  "student_id": int,
  "status": "PRESENT" | "LATE" | "ABSENT",
  "minutes_late": int,
  "recorded_at": string (ISO 8601)
}

--------------------------------------------------------------------
4. CHAIN OF THOUGHT (used when prompting an LLM to reason about edge cases)
--------------------------------------------------------------------
1. Parse scan_time and class_start into datetime objects.
2. Compute delta in minutes (scan_time - class_start).
3. Check for anomalies (negative delta, delta > 60 min -> flag as data error).
4. Apply thresholds: <=10 min -> PRESENT, 10-30 min -> LATE, >30 min -> ABSENT.
5. Return the final structured JSON.

--------------------------------------------------------------------
5. MULTI-STEP CHAINING (pipeline design)
--------------------------------------------------------------------
Step 1 (Validation Agent)     -> validate raw scanner payload
Step 2 (Classification Agent) -> compute status using threshold rule
Step 3 (Persistence Agent)    -> check duplicates, write to DB
Step 4 (Notification Agent)   -> notify parent/student if LATE/ABSENT
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from datetime import datetime, timedelta

app = FastAPI(title="Smart Attendance Management System")

GRACE_PERIOD_MIN = 10
LATE_CUTOFF_MIN = 30

# In-memory store for duplicate-scan checks (replace with real DB in production)
ATTENDANCE_LOG: dict[str, dict] = {}


class ScanRequest(BaseModel):
    student_id: int
    class_id: str
    scan_time: datetime
    class_start: datetime


class ScanResponse(BaseModel):
    student_id: int
    class_id: str
    status: str
    minutes_late: int
    recorded_at: datetime


# ---------- Step 1: Validation Agent ----------
def validate_scan(payload: ScanRequest) -> None:
    if payload.scan_time < payload.class_start - timedelta(minutes=60):
        raise HTTPException(400, "Scan time implausibly early; check clock sync.")
    if payload.scan_time > payload.class_start + timedelta(hours=6):
        raise HTTPException(400, "Scan time implausibly late; check clock sync.")


# ---------- Step 2: Classification Agent ----------
def evaluate_status(scan_time: datetime, class_start: datetime) -> tuple[str, int]:
    delta_min = (scan_time - class_start).total_seconds() / 60
    minutes_late = max(0, int(delta_min))

    if delta_min <= GRACE_PERIOD_MIN:
        return "PRESENT", minutes_late
    elif delta_min <= LATE_CUTOFF_MIN:
        return "LATE", minutes_late
    else:
        return "ABSENT", minutes_late


# ---------- Step 3: Persistence Agent ----------
def persist_record(record: dict) -> None:
    key = f"{record['student_id']}:{record['class_id']}:{record['recorded_at'].date()}"
    if key in ATTENDANCE_LOG:
        raise HTTPException(409, "Duplicate scan for this student/class/day.")
    ATTENDANCE_LOG[key] = record


# ---------- Step 4: Notification Agent (stub) ----------
def notify_if_needed(record: dict) -> None:
    if record["status"] in ("LATE", "ABSENT"):
        # e.g., send SMS/email/push notification
        print(f"[Notify] Student {record['student_id']} marked {record['status']}")


@app.post("/api/v1/attendance/scan", response_model=ScanResponse, status_code=201)
def record_scan(payload: ScanRequest):
    validate_scan(payload)
    status, minutes_late = evaluate_status(payload.scan_time, payload.class_start)

    record = {
        "student_id": payload.student_id,
        "class_id": payload.class_id,
        "status": status,
        "minutes_late": minutes_late,
        "recorded_at": payload.scan_time,
    }

    persist_record(record)
    notify_if_needed(record)

    return record
