"""
College ERP Integration Layer (Interface + Mock Adapter).

IMPORTANT NOTICE:
Real SKIT/RTU institutional ERP credentials and live HTTP endpoints are unavailable
in this development environment. `MockERPAdapter` provides realistic synthetic academic
records and subject-wise marks strictly for integration, testing, and demonstration.
Mock data MUST NOT be treated as a real institutional ERP connection.
"""

from abc import ABC, abstractmethod
import hashlib
import re
from typing import Any, Dict, List

from app.core.config import settings
from app.db.models import ERPRecordRepository, StudentProfileRepository


# Regex matchers mapping institutional ERP course names/codes to ML model's 7 courses
COURSE_MATCHERS: Dict[str, re.Pattern] = {
    "web_technologies": re.compile(r"\b(web|frontend|internet|html|css|javascript)\b", re.I),
    "dbms": re.compile(r"\b(database|dbms|sql|data base)\b", re.I),
    "dsa": re.compile(r"\b(data structures?|algorithms?|dsa|daa)\b", re.I),
    "iot_embedded": re.compile(r"\b(iot|embedded|microcontroller|microprocessor|sensor)\b", re.I),
    "ml_math": re.compile(r"\b(machine learning|artificial intelligence|ml|math|statistics|probability)\b", re.I),
    "cloud_computing": re.compile(r"\b(cloud|aws|distributed|virtualization)\b", re.I),
    "operating_systems": re.compile(r"\b(operating systems?|os|unix|linux)\b", re.I),
}

SYNTHETIC_ERP_DIRECTORY: Dict[str, Dict[str, Any]] = {
    "STU-2023-096": {
        "external_student_id": "STU-2023-096",
        "branch": "CSE (IoT)",
        "semester": 6,
        "cgpa": 8.62,
        "attendance_percent": 89.5,
        "subjects": [
            {"courseCode": "6CS4-01", "name": "Web Technologies", "semester": 5, "credits": 4, "score": 91.0, "grade": "A+"},
            {"courseCode": "5CS4-02", "name": "Database Management Systems (DBMS)", "semester": 5, "credits": 4, "score": 84.0, "grade": "A"},
            {"courseCode": "4CS4-03", "name": "Data Structures & Algorithms (DSA)", "semester": 4, "credits": 4, "score": 88.0, "grade": "A+"},
            {"courseCode": "6IOT4-04", "name": "IoT & Embedded Systems", "semester": 6, "credits": 4, "score": 85.0, "grade": "A"},
            {"courseCode": "5CS4-05", "name": "Machine Learning & Engineering Math", "semester": 5, "credits": 4, "score": 80.0, "grade": "A"},
            {"courseCode": "6CS4-06", "name": "Cloud Computing Architecture", "semester": 6, "credits": 3, "score": 82.0, "grade": "A"},
            {"courseCode": "4CS4-07", "name": "Operating Systems", "semester": 4, "credits": 4, "score": 82.0, "grade": "A"},
        ],
    },
    "SKIT/2023/CSE/0001": {
        "external_student_id": "SKIT/2023/CSE/0001",
        "branch": "CSE (AI/ML)",
        "semester": 6,
        "cgpa": 8.95,
        "attendance_percent": 92.0,
        "subjects": [
            {"courseCode": "6CS4-01", "name": "Web Technologies", "semester": 5, "credits": 4, "score": 78.0, "grade": "B+"},
            {"courseCode": "5CS4-02", "name": "Database Management Systems (DBMS)", "semester": 5, "credits": 4, "score": 88.0, "grade": "A+"},
            {"courseCode": "4CS4-03", "name": "Data Structures & Algorithms (DSA)", "semester": 4, "credits": 4, "score": 90.0, "grade": "A+"},
            {"courseCode": "6IOT4-04", "name": "IoT & Embedded Systems", "semester": 6, "credits": 4, "score": 72.0, "grade": "B"},
            {"courseCode": "5CS4-05", "name": "Machine Learning & Applied Statistics", "semester": 5, "credits": 4, "score": 95.0, "grade": "A+"},
            {"courseCode": "6CS4-06", "name": "Cloud Computing", "semester": 6, "credits": 3, "score": 81.0, "grade": "A"},
            {"courseCode": "4CS4-07", "name": "Operating Systems", "semester": 4, "credits": 4, "score": 83.0, "grade": "A"},
        ],
    },
}


class ERPConnector(ABC):
    """Abstract interface for college ERP academic record connectors."""

    @abstractmethod
    def fetch_student_record(self, student_id: str) -> Dict[str, Any]:
        """Retrieves academic records and subject-wise performance for a student."""
        pass


class MockERPAdapter(ERPConnector):
    """
    Deterministic mock ERP connector returning synthetic RTU/SKIT student academic records.
    NOT connected to a live institutional ERP system.
    """

    SOURCE_NAME = "MOCK_SKIT_ERP"

    def fetch_student_record(self, student_id: str) -> Dict[str, Any]:
        clean_id = (student_id or "").strip()
        if not clean_id:
            raise ValueError("student_id must be a non-empty string.")

        if clean_id in SYNTHETIC_ERP_DIRECTORY:
            rec = dict(SYNTHETIC_ERP_DIRECTORY[clean_id])
        else:
            rec = self._generate_deterministic_synthetic_record(clean_id)

        rec["source"] = self.SOURCE_NAME
        rec["is_mock"] = True
        rec["disclaimer"] = "MOCK_ERP_DATA: Synthetic academic record for testing; not a live ERP connection."
        rec["academic_scores"] = map_subjects_to_course_scores(rec["subjects"])
        return rec

    @staticmethod
    def _generate_deterministic_synthetic_record(student_id: str) -> Dict[str, Any]:
        digest = int(hashlib.sha256(student_id.encode("utf-8")).hexdigest()[:8], 16)
        base_score = 70 + (digest % 20)
        cgpa = round(min(9.6, max(6.2, (base_score + 4) / 10.0)), 2)
        offsets = [0, 3, 5, -2, 4, 1, 2]
        courses = [
            ("6CS4-01", "Web Technologies", 5, 4),
            ("5CS4-02", "Database Management Systems (DBMS)", 5, 4),
            ("4CS4-03", "Data Structures & Algorithms (DSA)", 4, 4),
            ("6IOT4-04", "IoT & Embedded Systems", 6, 4),
            ("5CS4-05", "Machine Learning & Mathematics", 5, 4),
            ("6CS4-06", "Cloud Computing", 6, 3),
            ("4CS4-07", "Operating Systems", 4, 4),
        ]
        subjects = []
        for idx, (code, name, sem, cred) in enumerate(courses):
            score = float(min(98.0, max(50.0, base_score + offsets[(idx + digest) % len(offsets)])))
            grade = "A+" if score >= 90 else ("A" if score >= 80 else ("B+" if score >= 70 else "B"))
            subjects.append({
                "courseCode": code,
                "name": name,
                "semester": sem,
                "credits": cred,
                "score": score,
                "grade": grade,
            })
        return {
            "external_student_id": student_id,
            "branch": "CSE (IoT)",
            "semester": 6,
            "cgpa": cgpa,
            "attendance_percent": round(78.0 + (digest % 18), 1),
            "subjects": subjects,
        }


def map_subjects_to_course_scores(subjects: List[Dict[str, Any]]) -> Dict[str, float]:
    """Maps ERP subject entries to the 7 canonical ML academic feature keys."""
    scores: Dict[str, float] = {}
    for canonical_course, pattern in COURSE_MATCHERS.items():
        matched = [
            float(subj["score"])
            for subj in subjects
            if subj.get("score") is not None
            and pattern.search(f"{subj.get('courseCode', '')} {subj.get('name', '')}")
        ]
        if matched:
            scores[canonical_course] = round(sum(matched) / len(matched), 2)
    return scores


class ERPService:
    """Service orchestrating ERP retrieval, validation, and profile synchronization."""

    def __init__(self, connector: ERPConnector | None = None) -> None:
        self.connector = connector or MockERPAdapter()

    def get_student_erp_record(self, student_id: str) -> Dict[str, Any]:
        return self.connector.fetch_student_record(student_id)

    def sync_for_user(self, user_id: str, external_student_id: str) -> Dict[str, Any]:
        profile = StudentProfileRepository.get_by_user_id(user_id)
        if not profile:
            raise KeyError("Student profile not found for authenticated user.")

        erp_data = self.connector.fetch_student_record(external_student_id)
        saved = ERPRecordRepository.save_snapshot(
            profile_id=profile["id"],
            external_student_id=erp_data["external_student_id"],
            source=erp_data["source"],
            branch=erp_data["branch"],
            semester=int(erp_data["semester"]),
            cgpa=float(erp_data["cgpa"]),
            attendance_percent=erp_data.get("attendance_percent"),
            subjects=erp_data["subjects"],
            course_scores=erp_data["academic_scores"],
            is_mock=bool(erp_data.get("is_mock", True)),
        )
        saved["disclaimer"] = erp_data.get("disclaimer", "")
        saved["erp_mode"] = settings.erp_mode
        return saved
