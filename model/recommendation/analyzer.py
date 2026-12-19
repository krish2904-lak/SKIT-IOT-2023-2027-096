"""
Student Profile Analyzer, Missing-Skill Identifier, and TF-IDF Cosine Similarity Scorer.
Combines deterministic feature analysis with NLP TF-IDF vector cosine similarity
to provide holistic profile diagnostics, matched/missing skill breakdowns,
learning-path suggestions, and content-based stack similarity scoring.
"""

from typing import Dict, Any, List, Tuple
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from model.preprocessing.features import ACADEMIC_COURSES, INTEREST_DOMAINS, TECHNICAL_SKILLS
from model.preprocessing.preprocessor import StudentDataPreprocessor
from model.recommendation.tech_stacks import TECH_STACK_CATALOG, get_stack_metadata
from model.recommendation.explainability import STACK_FEATURE_MAPPING


# Canonical skill groupings for profile strength reporting
SKILL_CATEGORIES: Dict[str, List[str]] = {
    "languages": ["python", "javascript", "typescript", "java", "cpp", "c", "sql", "html_css"],
    "frameworks": ["react", "nodejs", "express", "fastapi", "django", "flask", "pytorch", "tensorflow", "scikit_learn", "flutter"],
    "databases": ["mongodb", "postgresql", "mysql", "influxdb"],
    "devops_cloud": ["docker", "kubernetes", "aws", "linux", "git"],
    "iot_embedded": ["arduino", "esp32", "mqtt", "raspberry_pi"],
}


class StackSimilarityScorer:
    """
    TF-IDF + Cosine Similarity scorer comparing a student's skill/interest/goal text profile
    against each of the 7 technology stack corpus documents.
    """

    _instance = None

    def __init__(self):
        self.stack_codes: List[str] = list(TECH_STACK_CATALOG.keys())
        self.stack_documents: List[str] = [
            self._build_stack_document(code) for code in self.stack_codes
        ]
        self.vectorizer = TfidfVectorizer(
            lowercase=True,
            ngram_range=(1, 2),
            token_pattern=r"(?u)\b[a-zA-Z0-9_+#.-]+\b",
        )
        self.stack_matrix = self.vectorizer.fit_transform(self.stack_documents)

    @classmethod
    def get_instance(cls) -> "StackSimilarityScorer":
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    @staticmethod
    def _build_stack_document(stack_code: str) -> str:
        meta = TECH_STACK_CATALOG[stack_code]
        mapping = STACK_FEATURE_MAPPING.get(stack_code, {})
        parts: List[str] = [
            meta.get("title", ""),
            meta.get("category", ""),
            meta.get("summary", ""),
            " ".join(meta.get("target_roles", [])),
        ]
        for tech in meta.get("technologies", []):
            parts.append(tech.get("name", ""))
            parts.append(tech.get("description", ""))
        for skill_tok in mapping.get("primary_skills", []):
            clean = skill_tok.replace("skill_", "").replace("_", " ")
            parts.append(clean)
            parts.append(clean)  # weight primary skills
        interest_tok = mapping.get("primary_interest", "").replace("interest_", "").replace("_", " ")
        parts.append(interest_tok)
        for step in meta.get("roadmap", []):
            parts.append(step.get("title", ""))
            parts.extend(step.get("topics", []))
        return " ".join(parts)

    def _build_student_document(self, student_data: Dict[str, Any], preprocessor: StudentDataPreprocessor) -> str:
        tokens: List[str] = []

        # Skills (repeat advanced skills so proficiency influences TF-IDF term frequency)
        skills = student_data.get("skills", [])
        if isinstance(skills, str):
            skills = [s.strip() for s in skills.split(",") if s.strip()]
        if isinstance(skills, list):
            for s in skills:
                if isinstance(s, dict):
                    raw_name = str(s.get("name", "")).strip()
                    level = str(s.get("level", "intermediate")).strip().lower()
                    canon = preprocessor._canonicalize_skill(raw_name) or raw_name.lower()
                    repeat = 3 if level in ("advanced", "expert") else (2 if level == "intermediate" else 1)
                    if canon:
                        tokens.extend([canon.replace("_", " ")] * repeat)
                elif isinstance(s, str):
                    canon = preprocessor._canonicalize_skill(s) or s.strip().lower()
                    if canon:
                        tokens.extend([canon.replace("_", " ")] * 2)

        # Resume features (if provided directly)
        rf = student_data.get("resume_features")
        if isinstance(rf, dict):
            for k, v in rf.items():
                if k.startswith("skill_") and isinstance(v, (int, float)) and v > 0:
                    tokens.append(k.replace("skill_", "").replace("_", " "))

        # Interests
        interests = student_data.get("interests", [])
        if isinstance(interests, str):
            interests = [i.strip() for i in interests.split(",") if i.strip()]
        if isinstance(interests, list):
            for item in interests:
                canon = preprocessor._canonicalize_interest(item) or str(item).strip().lower()
                if canon:
                    tokens.extend([canon.replace("_", " ")] * 2)

        # Optional career goal / preferred role
        for key in ("career_goal", "preferred_role", "preferred_career"):
            val = student_data.get(key)
            if isinstance(val, str) and val.strip():
                tokens.append(val.strip())

        return " ".join(tokens) if tokens else "general engineering computer science"

    def compute_similarities(self, student_data: Dict[str, Any]) -> Dict[str, float]:
        """Returns normalized cosine similarity scores [0.0, 1.0] for each stack_code."""
        preprocessor = StudentDataPreprocessor()
        student_doc = self._build_student_document(student_data, preprocessor)
        student_vec = self.vectorizer.transform([student_doc])
        sims = cosine_similarity(student_vec, self.stack_matrix)[0]
        return {
            code: round(float(max(0.0, min(1.0, score))), 4)
            for code, score in zip(self.stack_codes, sims)
        }


def analyze_stack_fit(
    student_data: Dict[str, Any],
    stack_code: str,
    preprocessor: StudentDataPreprocessor | None = None,
) -> Dict[str, Any]:
    """
    Identifies matched skills, missing skills, and next learning steps
    for a student profile relative to a specific technology stack.
    """
    prep = preprocessor or StudentDataPreprocessor()
    feature_vec = prep.transform_single(student_data)
    feature_dict = dict(zip(prep.get_feature_names(), feature_vec))

    # Extract all canonical skills possessed by the student (> 0)
    possessed_skills: set[str] = {
        skill
        for skill in TECHNICAL_SKILLS
        if feature_dict.get(f"skill_{skill}", 0.0) > 0.0
    }

    mapping = STACK_FEATURE_MAPPING.get(stack_code, {})
    meta = get_stack_metadata(stack_code)

    # Required / primary skills from mapping (strip 'skill_' prefix)
    target_skills_raw = mapping.get("primary_skills", []) + mapping.get("critical_gap_skills", [])
    seen: set[str] = set()
    target_skills: List[str] = []
    for raw in target_skills_raw:
        clean = raw.replace("skill_", "")
        if clean not in seen:
            seen.add(clean)
            target_skills.append(clean)

    matched_skills: List[str] = []
    missing_skills: List[str] = []

    for sk in target_skills:
        # Check canonical match or feature_dict match
        if sk in possessed_skills or feature_dict.get(f"skill_{sk}", 0.0) > 0.0:
            matched_skills.append(sk)
        else:
            missing_skills.append(sk)

    # Build next_to_learn from remedies + missing skills + Phase 1 roadmap topics
    remedies = mapping.get("remedies", {})
    next_to_learn: List[str] = []
    for miss in missing_skills:
        feat_key = f"skill_{miss}"
        if feat_key in remedies:
            next_to_learn.append(remedies[feat_key][0])
        else:
            next_to_learn.append(f"Learn {miss.replace('_', ' ').title()}")

    if not next_to_learn:
        roadmap = meta.get("roadmap", [])
        if roadmap:
            next_to_learn = list(roadmap[0].get("topics", [])[:3])

    return {
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "next_to_learn": next_to_learn[:5],
    }


def analyze_student_profile(student_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Produces a structured profile analysis covering academic standing,
    skill coverage by category, interest alignment, readiness score, and TF-IDF stack similarities.
    """
    prep = StudentDataPreprocessor()
    vec = prep.transform_single(student_data)
    fdict = dict(zip(prep.get_feature_names(), vec))

    cgpa = round(float(fdict["cgpa"] * 10.0), 2)
    course_scores = {
        course: round(float(fdict[f"course_{course}"] * 100.0), 1)
        for course in ACADEMIC_COURSES
    }
    strongest_courses = sorted(course_scores.items(), key=lambda x: x[1], reverse=True)[:3]

    # Skill coverage per category
    category_summary: Dict[str, Any] = {}
    total_skills = 0
    for cat, sk_list in SKILL_CATEGORIES.items():
        present = [s for s in sk_list if fdict.get(f"skill_{s}", 0.0) > 0.0]
        total_skills += len(present)
        category_summary[cat] = {
            "count": len(present),
            "total": len(sk_list),
            "skills": present,
        }

    declared_interests = [
        dom for dom in INTEREST_DOMAINS if fdict.get(f"interest_{dom}", 0.0) > 0.0
    ]

    projects = int(round(fdict["projects_completed"] * 10.0))
    certs = int(round(fdict["certifications_count"] * 5.0))

    # Readiness index (0-100) from academic average (40%), skill breadth (40%), portfolio (20%)
    avg_course = sum(course_scores.values()) / max(1, len(course_scores))
    acad_component = min(100.0, (cgpa / 10.0 * 50.0) + (avg_course * 0.5)) * 0.40
    skill_component = min(100.0, (total_skills / 8.0) * 100.0) * 0.40
    portfolio_component = min(100.0, ((projects / 4.0) * 60.0) + ((certs / 2.0) * 40.0)) * 0.20
    readiness_score = round(acad_component + skill_component + portfolio_component, 1)

    readiness_tier = (
        "Production Ready" if readiness_score >= 75
        else ("Developing" if readiness_score >= 50 else "Foundational")
    )

    similarities = StackSimilarityScorer.get_instance().compute_similarities(student_data)
    top_similar_stacks = [
        {"stack_code": code, "similarity_score": score}
        for code, score in sorted(similarities.items(), key=lambda x: x[1], reverse=True)[:3]
    ]

    return {
        "cgpa": cgpa,
        "average_course_score": round(avg_course, 1),
        "strongest_courses": [{"course": c, "score": s} for c, s in strongest_courses],
        "active_skills_count": total_skills,
        "skill_categories": category_summary,
        "declared_interests": declared_interests,
        "projects_completed": projects,
        "certifications_count": certs,
        "profile_readiness_score": readiness_score,
        "readiness_tier": readiness_tier,
        "tfidf_stack_similarities": similarities,
        "top_similar_stacks": top_similar_stacks,
    }
