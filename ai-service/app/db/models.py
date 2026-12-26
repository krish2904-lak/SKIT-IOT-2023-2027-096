"""
Relational Repository / Data Access Layer for Users, Student Profiles, Skills,
Interests, ERP Academic Records, Resume Metadata, and Recommendation History.
"""

import datetime
import json
import uuid
from typing import Any, Dict, List, Optional

from .database import get_connection


def _utc_now_iso() -> str:
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def _new_id(prefix: str) -> str:
    return f"{prefix}_{uuid.uuid4().hex[:12]}"


class UserRepository:
    """CRUD operations for authenticated student/admin accounts."""

    @staticmethod
    def create_user(
        email: str,
        password_hash: str,
        full_name: str,
        student_id: str,
        role: str = "student",
    ) -> Dict[str, Any]:
        user_id = _new_id("usr")
        now = _utc_now_iso()
        norm_email = email.strip().lower()
        norm_sid = student_id.strip()
        with get_connection() as conn:
            conn.execute(
                """
                INSERT INTO users (id, email, password_hash, full_name, student_id, role, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (user_id, norm_email, password_hash, full_name.strip(), norm_sid, role, now),
            )
        return {
            "id": user_id,
            "email": norm_email,
            "full_name": full_name.strip(),
            "student_id": norm_sid,
            "role": role,
            "created_at": now,
        }

    @staticmethod
    def get_by_email(email: str) -> Optional[Dict[str, Any]]:
        with get_connection() as conn:
            row = conn.execute(
                "SELECT * FROM users WHERE email = ?",
                (email.strip().lower(),),
            ).fetchone()
            return dict(row) if row else None

    @staticmethod
    def get_by_id(user_id: str) -> Optional[Dict[str, Any]]:
        with get_connection() as conn:
            row = conn.execute(
                "SELECT id, email, full_name, student_id, role, created_at FROM users WHERE id = ?",
                (user_id,),
            ).fetchone()
            return dict(row) if row else None


class StudentProfileRepository:
    """Manages student profiles along with normalized skills and interests."""

    @staticmethod
    def get_or_create_for_user(
        user_id: str,
        student_id: str,
        branch: str = "CSE (IoT)",
        semester: int = 6,
        cgpa: float = 7.5,
    ) -> Dict[str, Any]:
        with get_connection() as conn:
            existing = conn.execute(
                "SELECT * FROM student_profiles WHERE user_id = ?",
                (user_id,),
            ).fetchone()
            if existing:
                return StudentProfileRepository._hydrate_profile(conn, dict(existing))

            profile_id = _new_id("prof")
            now = _utc_now_iso()
            conn.execute(
                """
                INSERT INTO student_profiles (
                    id, user_id, student_id, branch, semester, cgpa,
                    projects_completed, certifications_count, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, 1, 0, ?)
                """,
                (profile_id, user_id, student_id, branch, semester, cgpa, now),
            )
            created = conn.execute(
                "SELECT * FROM student_profiles WHERE id = ?",
                (profile_id,),
            ).fetchone()
            return StudentProfileRepository._hydrate_profile(conn, dict(created))

    @staticmethod
    def get_by_user_id(user_id: str) -> Optional[Dict[str, Any]]:
        with get_connection() as conn:
            row = conn.execute(
                "SELECT * FROM student_profiles WHERE user_id = ?",
                (user_id,),
            ).fetchone()
            if not row:
                return None
            return StudentProfileRepository._hydrate_profile(conn, dict(row))

    @staticmethod
    def update_profile(user_id: str, updates: Dict[str, Any]) -> Dict[str, Any]:
        allowed = {
            "branch",
            "semester",
            "cgpa",
            "projects_completed",
            "certifications_count",
            "career_goal",
            "learning_pace",
            "weekly_hours",
        }
        filtered = {k: v for k, v in updates.items() if k in allowed and v is not None}
        now = _utc_now_iso()
        with get_connection() as conn:
            row = conn.execute(
                "SELECT * FROM student_profiles WHERE user_id = ?",
                (user_id,),
            ).fetchone()
            if not row:
                raise KeyError("Student profile not found")

            if filtered:
                set_clause = ", ".join(f"{col} = ?" for col in filtered.keys())
                params = list(filtered.values()) + [now, user_id]
                conn.execute(
                    f"UPDATE student_profiles SET {set_clause}, updated_at = ? WHERE user_id = ?",
                    params,
                )

            updated = conn.execute(
                "SELECT * FROM student_profiles WHERE user_id = ?",
                (user_id,),
            ).fetchone()
            return StudentProfileRepository._hydrate_profile(conn, dict(updated))

    @staticmethod
    def replace_skills(profile_id: str, skills: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        now = _utc_now_iso()
        with get_connection() as conn:
            conn.execute("DELETE FROM student_skills WHERE profile_id = ?", (profile_id,))
            for item in skills:
                conn.execute(
                    """
                    INSERT INTO student_skills (id, profile_id, name, canonical_name, level, source, updated_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        _new_id("sk"),
                        profile_id,
                        item["name"],
                        item["canonical_name"],
                        item.get("level", "intermediate"),
                        item.get("source", "SELF_REPORTED"),
                        now,
                    ),
                )
            conn.execute(
                "UPDATE student_profiles SET updated_at = ? WHERE id = ?",
                (now, profile_id),
            )
            rows = conn.execute(
                "SELECT name, canonical_name, level, source, updated_at FROM student_skills WHERE profile_id = ?",
                (profile_id,),
            ).fetchall()
            return [dict(r) for r in rows]

    @staticmethod
    def replace_interests(profile_id: str, interests: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        now = _utc_now_iso()
        with get_connection() as conn:
            conn.execute("DELETE FROM student_interests WHERE profile_id = ?", (profile_id,))
            for idx, item in enumerate(interests, start=1):
                conn.execute(
                    """
                    INSERT INTO student_interests (id, profile_id, domain, priority, source)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (
                        _new_id("int"),
                        profile_id,
                        item["domain"],
                        item.get("priority", idx),
                        item.get("source", "STUDENT_SELECTED"),
                    ),
                )
            conn.execute(
                "UPDATE student_profiles SET updated_at = ? WHERE id = ?",
                (now, profile_id),
            )
            rows = conn.execute(
                "SELECT domain, priority, source FROM student_interests WHERE profile_id = ? ORDER BY priority ASC",
                (profile_id,),
            ).fetchall()
            return [dict(r) for r in rows]

    @staticmethod
    def _hydrate_profile(conn: Any, profile: Dict[str, Any]) -> Dict[str, Any]:
        pid = profile["id"]
        skills_rows = conn.execute(
            "SELECT name, canonical_name, level, source, updated_at FROM student_skills WHERE profile_id = ?",
            (pid,),
        ).fetchall()
        interest_rows = conn.execute(
            "SELECT domain, priority, source FROM student_interests WHERE profile_id = ? ORDER BY priority ASC",
            (pid,),
        ).fetchall()
        erp_row = conn.execute(
            "SELECT * FROM erp_academic_records WHERE profile_id = ? ORDER BY synced_at DESC LIMIT 1",
            (pid,),
        ).fetchone()

        profile["skills"] = [dict(r) for r in skills_rows]
        profile["interests"] = [dict(r) for r in interest_rows]
        if erp_row:
            erp_dict = dict(erp_row)
            erp_dict["subjects"] = json.loads(erp_dict.pop("subjects_json", "[]"))
            erp_dict["academic_scores"] = json.loads(erp_dict.pop("course_scores_json", "{}"))
            erp_dict["is_mock"] = bool(erp_dict.get("is_mock", 1))
            profile["latest_erp_record"] = erp_dict
        else:
            profile["latest_erp_record"] = None
        return profile


class ERPRecordRepository:
    """Stores and retrieves synced institutional ERP snapshots."""

    @staticmethod
    def save_snapshot(
        profile_id: str,
        external_student_id: str,
        source: str,
        branch: str,
        semester: int,
        cgpa: float,
        attendance_percent: Optional[float],
        subjects: List[Dict[str, Any]],
        course_scores: Dict[str, float],
        is_mock: bool = True,
    ) -> Dict[str, Any]:
        rec_id = _new_id("erp")
        now = _utc_now_iso()
        with get_connection() as conn:
            conn.execute(
                """
                INSERT INTO erp_academic_records (
                    id, profile_id, external_student_id, source, branch, semester,
                    cgpa, attendance_percent, subjects_json, course_scores_json,
                    is_mock, synced_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    rec_id,
                    profile_id,
                    external_student_id,
                    source,
                    branch,
                    semester,
                    cgpa,
                    attendance_percent,
                    json.dumps(subjects),
                    json.dumps(course_scores),
                    1 if is_mock else 0,
                    now,
                ),
            )
            # Sync authoritative branch/semester/cgpa onto profile
            conn.execute(
                """
                UPDATE student_profiles
                SET branch = ?, semester = ?, cgpa = ?, updated_at = ?
                WHERE id = ?
                """,
                (branch, semester, cgpa, now, profile_id),
            )
        return {
            "id": rec_id,
            "profile_id": profile_id,
            "external_student_id": external_student_id,
            "source": source,
            "branch": branch,
            "semester": semester,
            "cgpa": cgpa,
            "attendance_percent": attendance_percent,
            "subjects": subjects,
            "academic_scores": course_scores,
            "is_mock": is_mock,
            "synced_at": now,
        }


class ResumeMetadataRepository:
    """Stores extracted resume metadata only (never stores raw resume files or PII text)."""

    @staticmethod
    def save_metadata(
        profile_id: str,
        file_name: str,
        content_type: str,
        size_bytes: int,
        extraction_method: str,
        extracted_skills: List[Dict[str, Any]],
        extracted_domains: List[str],
        projects_count: int,
        certifications_count: int,
        cgpa_hint: Optional[float],
    ) -> Dict[str, Any]:
        rec_id = _new_id("res")
        now = _utc_now_iso()
        with get_connection() as conn:
            conn.execute(
                """
                INSERT INTO resume_records (
                    id, profile_id, file_name, content_type, size_bytes,
                    extraction_method, extracted_skills_json, extracted_domains_json,
                    projects_count, certifications_count, cgpa_hint, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    rec_id,
                    profile_id,
                    file_name,
                    content_type,
                    size_bytes,
                    extraction_method,
                    json.dumps(extracted_skills),
                    json.dumps(extracted_domains),
                    projects_count,
                    certifications_count,
                    cgpa_hint,
                    now,
                ),
            )
        return {
            "id": rec_id,
            "profile_id": profile_id,
            "file_name": file_name,
            "content_type": content_type,
            "size_bytes": size_bytes,
            "extraction_method": extraction_method,
            "projects_count": projects_count,
            "certifications_count": certifications_count,
            "cgpa_hint": cgpa_hint,
            "created_at": now,
        }


class RecommendationHistoryRepository:
    """Persists and queries student tech-stack recommendation history."""

    @staticmethod
    def save_record(
        user_id: Optional[str],
        student_id: str,
        request_snapshot: Dict[str, Any],
        response_payload: Dict[str, Any],
        explain_included: bool,
    ) -> Dict[str, Any]:
        rec_id = _new_id("hist")
        now = _utc_now_iso()
        primary = response_payload.get("primary_recommendation") or {}
        primary_code = primary.get("stack_code", "UNKNOWN")
        primary_title = primary.get("title", "Unknown")
        match_score = float(primary.get("matchScore", 0.0))
        model_version = str(response_payload.get("model_version", "unknown"))

        with get_connection() as conn:
            conn.execute(
                """
                INSERT INTO recommendation_history (
                    id, user_id, student_id, primary_stack_code, primary_stack_title,
                    match_score, model_version, explain_included,
                    request_snapshot_json, response_payload_json, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    rec_id,
                    user_id,
                    student_id,
                    primary_code,
                    primary_title,
                    match_score,
                    model_version,
                    1 if explain_included else 0,
                    json.dumps(request_snapshot),
                    json.dumps(response_payload),
                    now,
                ),
            )
        return {
            "id": rec_id,
            "user_id": user_id,
            "student_id": student_id,
            "primary_stack_code": primary_code,
            "primary_stack_title": primary_title,
            "match_score": match_score,
            "model_version": model_version,
            "explain_included": explain_included,
            "created_at": now,
        }

    @staticmethod
    def list_for_user(user_id: str, limit: int = 20) -> List[Dict[str, Any]]:
        with get_connection() as conn:
            rows = conn.execute(
                """
                SELECT id, user_id, student_id, primary_stack_code, primary_stack_title,
                       match_score, model_version, explain_included, created_at
                FROM recommendation_history
                WHERE user_id = ?
                ORDER BY created_at DESC
                LIMIT ?
                """,
                (user_id, limit),
            ).fetchall()
            results = []
            for r in rows:
                d = dict(r)
                d["explain_included"] = bool(d["explain_included"])
                results.append(d)
            return results

    @staticmethod
    def get_for_user(record_id: str, user_id: str) -> Optional[Dict[str, Any]]:
        with get_connection() as conn:
            row = conn.execute(
                """
                SELECT * FROM recommendation_history
                WHERE id = ? AND user_id = ?
                """,
                (record_id, user_id),
            ).fetchone()
            if not row:
                return None
            d = dict(row)
            d["explain_included"] = bool(d["explain_included"])
            d["request_snapshot"] = json.loads(d.pop("request_snapshot_json", "{}"))
            d["response_payload"] = json.loads(d.pop("response_payload_json", "{}"))
            return d

    @staticmethod
    def delete_for_user(record_id: str, user_id: str) -> bool:
        with get_connection() as conn:
            cur = conn.execute(
                "DELETE FROM recommendation_history WHERE id = ? AND user_id = ?",
                (record_id, user_id),
            )
            return cur.rowcount > 0
