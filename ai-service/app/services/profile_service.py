"""Service layer for managing student profiles, skills, interests, and AI profile analysis."""

from typing import Any, Dict, List
from fastapi import HTTPException, status

from app.db.models import StudentProfileRepository
from model.preprocessing.preprocessor import StudentDataPreprocessor
from model.recommendation.analyzer import analyze_student_profile


class ProfileService:
    """Handles student profile retrieval, updates, canonicalization, and analysis."""

    @staticmethod
    def get_profile(user_id: str, student_id: str | None = None) -> Dict[str, Any]:
        profile = StudentProfileRepository.get_by_user_id(user_id)
        if not profile:
            if not student_id:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Student profile not found.")
            profile = StudentProfileRepository.get_or_create_for_user(user_id=user_id, student_id=student_id)
        return profile

    @staticmethod
    def update_profile(user_id: str, updates: Dict[str, Any]) -> Dict[str, Any]:
        try:
            return StudentProfileRepository.update_profile(user_id, updates)
        except KeyError:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Student profile not found.")

    @staticmethod
    def update_skills(user_id: str, skills: List[Dict[str, Any]]) -> Dict[str, Any]:
        profile = ProfileService.get_profile(user_id)
        prep = StudentDataPreprocessor()

        normalized: List[Dict[str, Any]] = []
        seen: set[str] = set()
        for item in skills:
            raw_name = str(item.get("name", "")).strip()
            if not raw_name:
                continue
            canon = prep._canonicalize_skill(raw_name) or raw_name.lower().replace(" ", "_")
            if canon in seen:
                continue
            seen.add(canon)
            level = str(item.get("level", "intermediate")).strip().lower()
            if level not in ("beginner", "intermediate", "advanced", "expert", "unknown"):
                level = "intermediate"
            source = str(item.get("source", "SELF_REPORTED")).strip().upper()
            if source not in ("SELF_REPORTED", "ERP_COURSEWORK", "RESUME_PARSED", "RESUME_RULE", "RESUME_LLM", "MANUAL"):
                source = "SELF_REPORTED"
            normalized.append({
                "name": raw_name,
                "canonical_name": canon,
                "level": level,
                "source": source,
            })

        saved_skills = StudentProfileRepository.replace_skills(profile["id"], normalized)
        return {"profile_id": profile["id"], "skills": saved_skills}

    @staticmethod
    def update_interests(user_id: str, interests: List[Dict[str, Any]]) -> Dict[str, Any]:
        profile = ProfileService.get_profile(user_id)
        prep = StudentDataPreprocessor()

        normalized: List[Dict[str, Any]] = []
        seen: set[str] = set()
        for idx, item in enumerate(interests, start=1):
            raw_dom = str(item.get("domain", "")).strip()
            if not raw_dom:
                continue
            canon = prep._canonicalize_interest(raw_dom) or raw_dom.lower().replace(" ", "_")
            if canon in seen:
                continue
            seen.add(canon)
            source = str(item.get("source", "STUDENT_SELECTED")).strip().upper()
            if source not in ("STUDENT_SELECTED", "INFERRED"):
                source = "STUDENT_SELECTED"
            normalized.append({
                "domain": canon,
                "priority": int(item.get("priority", idx)),
                "source": source,
            })

        saved_interests = StudentProfileRepository.replace_interests(profile["id"], normalized)
        return {"profile_id": profile["id"], "interests": saved_interests}

    @staticmethod
    def build_inference_payload(profile: Dict[str, Any]) -> Dict[str, Any]:
        """Builds an ML-ready dictionary combining student profile + latest ERP snapshot."""
        erp = profile.get("latest_erp_record") or {}
        academic_scores = erp.get("academic_scores") or {}
        return {
            "student_id": profile["student_id"],
            "branch": erp.get("branch", profile.get("branch", "CSE (IoT)")),
            "semester": erp.get("semester", profile.get("semester", 6)),
            "cgpa": erp.get("cgpa", profile.get("cgpa", 7.5)),
            "academic_scores": academic_scores,
            "skills": [
                {"name": s["canonical_name"], "level": s["level"], "source": s["source"]}
                for s in profile.get("skills", [])
            ],
            "interests": [i["domain"] for i in profile.get("interests", [])],
            "projects_completed": profile.get("projects_completed", 1),
            "certifications_count": profile.get("certifications_count", 0),
            "career_goal": profile.get("career_goal"),
        }

    @staticmethod
    def analyze_profile(user_id: str) -> Dict[str, Any]:
        profile = ProfileService.get_profile(user_id)
        payload = ProfileService.build_inference_payload(profile)
        analysis = analyze_student_profile(payload)
        analysis["student_id"] = profile["student_id"]
        analysis["erp_synced"] = bool(profile.get("latest_erp_record"))
        return analysis
