from typing import Any, Dict, List

from app.services.ai.base import BaseAIService


class MockAIService(BaseAIService):
    """Deterministic AI service used strictly for automated unit/integration tests."""

    provider_name = "mock"

    def __init__(self) -> None:
        self.last_usage = {
            "model_name": "mock-gemini-2.5-flash",
            "prompt_tokens": 120,
            "output_tokens": 240,
            "latency_ms": 15,
        }

    def generate_career_recommendations(
        self,
        context: Dict[str, Any],
        refinement_notes: str | None = None,
        focus_pathway_types: List[str] | None = None,
    ) -> List[Dict[str, Any]]:
        records = context.get("verified_academic_records") or []
        edu = context.get("profile", {}).get("current_education_level") or "HSC"
        qual_ref = (
            f"{records[0].get('examination_name') or records[0].get('education_level')} ({records[0].get('gpa_or_cgpa') or 'verified'})"
            if records
            else f"{edu} academic background"
        )
        return [
            {
                "career_title": "Software Engineer",
                "career_slug": "software-engineer",
                "career_category": "Software & AI Engineering",
                "pathway_type": "technical",
                "why_suitable": f"Matches your verified {qual_ref} and stated interest in technology and problem solving.",
                "relevant_qualifications": [qual_ref],
                "relevant_strengths": ["Quantitative reasoning", "Structured problem solving"],
                "required_skills": ["Python", "TypeScript", "SQL", "Git & Version Control", "REST API Design"],
                "missing_skills": ["REST API Design", "Automated Testing"],
                "recommended_next_steps": [
                    "Build a tested REST API project using Python and SQL",
                    "Practice core data structures weekly",
                ],
                "alternative_paths": ["B.Sc. in CSE/SWE", "Diploma + Junior Developer Track"],
                "evidence_level": "strong" if records else "preliminary",
                "limitations_and_requirements": [
                    "General guidance only; hiring depends on portfolio and technical interviews, not GPA alone."
                ],
                "follow_up_questions": ["Do you prefer backend systems or user-facing web interfaces?"],
            },
            {
                "career_title": "Data Analyst & BI Specialist",
                "career_slug": "data-analyst",
                "career_category": "Data Science & Analytics",
                "pathway_type": "technical",
                "why_suitable": f"Aligns with quantitative coursework in your {qual_ref} profile.",
                "relevant_qualifications": [qual_ref],
                "relevant_strengths": ["Analytical thinking"],
                "required_skills": ["SQL", "Spreadsheets (Excel/Sheets)", "Python", "Data Visualization"],
                "missing_skills": ["SQL", "Data Visualization"],
                "recommended_next_steps": ["Complete an SQL exploratory case study on public data"],
                "alternative_paths": ["B.Sc. in Statistics/Economics", "BBA in MIS"],
                "evidence_level": "moderate",
                "limitations_and_requirements": [
                    "Does not guarantee placement; requires domain communication practice."
                ],
                "follow_up_questions": ["Are you interested in business analytics or academic research?"],
            },
            {
                "career_title": "B.Sc. Computer Science Academic Track",
                "career_slug": "software-engineer",
                "career_category": "Software & AI Engineering",
                "pathway_type": "academic",
                "why_suitable": "Provides formal theoretical foundations for research or engineering careers.",
                "relevant_qualifications": [qual_ref],
                "relevant_strengths": ["Academic consistency"],
                "required_skills": ["Mathematics", "Python", "Academic Writing"],
                "missing_skills": ["Academic Writing"],
                "recommended_next_steps": ["Verify admission requirements directly with target universities"],
                "alternative_paths": ["Public university admission track", "Private university merit track"],
                "evidence_level": "moderate",
                "limitations_and_requirements": ["University admission eligibility depends on official board/test rules."],
                "follow_up_questions": ["Which study locations or budget ranges do you prefer?"],
            },
        ]

    def generate_skill_gap_analysis(
        self,
        context: Dict[str, Any],
        career_title: str,
        career_catalog_entry: Dict[str, Any] | None = None,
    ) -> Dict[str, Any]:
        student_skills = {s["skill_name"].lower(): s for s in context.get("skills", [])}
        required = (career_catalog_entry or {}).get("core_skills") or [
            "Python", "SQL", "Git & Version Control", "REST API Design"
        ]
        existing = []
        missing = []
        for sk in required:
            if sk.lower() in student_skills:
                existing.append({"skill": sk, "evidence": f"Reported as {student_skills[sk.lower()]['status']}"})
            else:
                missing.append({
                    "skill": sk,
                    "priority": "high",
                    "estimated_learning_effort": "2-4 weeks",
                    "why_needed": f"Core competency for {career_title}.",
                })
        return {
            "methodology_explanation": "Compared your verified profile and confirmed skill list against target role expectations.",
            "existing_relevant_skills": existing,
            "skills_to_improve": [{"skill": "Problem Solving", "current_state": "developing", "why_needed": "Technical interviews and debugging"}],
            "missing_skills": missing,
            "learning_priorities": [m["skill"] for m in missing[:3]] or ["Build applied portfolio project"],
            "suggested_projects": [
                {
                    "title": f"{career_title} Starter Capstone",
                    "description": "Build and document a small real-world project with tests.",
                    "skills_practiced": required[:3],
                }
            ],
            "limitations_note": "Mock test analysis for automated verification; not a psychometric measurement.",
        }

    def generate_roadmap(
        self,
        context: Dict[str, Any],
        career_title: str,
        weekly_hours: int | None = None,
        budget_context: str | None = None,
        learning_style: str | None = None,
    ) -> Dict[str, Any]:
        hrs = weekly_hours or 10
        return {
            "summary": f"A structured roadmap toward {career_title} paced at ~{hrs} hrs/week ({learning_style or 'hands-on'}).",
            "disclaimer": "This roadmap is a personalized learning plan for guidance only and does not guarantee admission, scholarships, or employment.",
            "milestones": [
                {
                    "order_index": 1,
                    "stage": "Foundation",
                    "title": "Core Language & Problem-Solving Basics",
                    "explanation": "Master fundamentals of syntax, control flow, and debugging.",
                    "why_it_matters": "Every advanced topic depends on reliable basics.",
                    "required_skills": ["Python", "Git & Version Control"],
                    "recommended_activities": ["Read official Python tutorial", "Solve 15 small exercises"],
                    "suggested_resources": [{"title": "Official Python Tutorial", "type": "documentation", "note": "Free official docs"}],
                    "estimated_effort": f"3 weeks at {hrs} hrs/week",
                    "prerequisites": [],
                    "completion_criteria": "Complete 3 small CLI scripts committed to Git.",
                },
                {
                    "order_index": 2,
                    "stage": "Skill development",
                    "title": "Relational Databases & APIs",
                    "explanation": "Learn SQL schemas, querying, and REST API design.",
                    "why_it_matters": "Core day-to-day engineering workflow.",
                    "required_skills": ["SQL", "REST API Design"],
                    "recommended_activities": ["Build a CRUD API with FastAPI & SQLite"],
                    "suggested_resources": [{"title": "FastAPI User Guide", "type": "documentation", "note": "Free official docs"}],
                    "estimated_effort": f"4 weeks at {hrs} hrs/week",
                    "prerequisites": ["Core Language & Problem-Solving Basics"],
                    "completion_criteria": "API handles validation and passes automated tests.",
                },
                {
                    "order_index": 3,
                    "stage": "Practical projects",
                    "title": "End-to-End Portfolio Project",
                    "explanation": "Combine frontend, backend, and documentation in one project.",
                    "why_it_matters": "Demonstrates real capability to mentors and employers.",
                    "required_skills": ["Automated Testing", "REST API Design"],
                    "recommended_activities": ["Deploy locally, write README, and run test suite"],
                    "suggested_resources": [],
                    "estimated_effort": f"4 weeks at {hrs} hrs/week",
                    "prerequisites": ["Relational Databases & APIs"],
                    "completion_criteria": "Published repository with clear documentation and tests.",
                },
            ],
        }

    def regenerate_roadmap_section(
        self,
        context: Dict[str, Any],
        career_title: str,
        stage: str,
        adjustment_notes: str | None = None,
    ) -> List[Dict[str, Any]]:
        return [
            {
                "order_index": 1,
                "stage": stage,
                "title": f"Refined {stage} Milestone for {career_title}",
                "explanation": f"Updated based on your note: {adjustment_notes or 'tailored focus'}.",
                "why_it_matters": "Keeps your roadmap aligned with current goals.",
                "required_skills": ["Focused Practice"],
                "recommended_activities": ["Complete a focused mini-deliverable"],
                "suggested_resources": [],
                "estimated_effort": "2 weeks",
                "prerequisites": [],
                "completion_criteria": "Mini-deliverable reviewed and documented.",
            }
        ]

    def chat_copilot(
        self,
        context: Dict[str, Any],
        history: List[Dict[str, str]],
        user_message: str,
    ) -> Dict[str, Any]:
        edu = context.get("profile", {}).get("current_education_level") or "your current level"
        target = context.get("profile", {}).get("target_career_title") or "your target career"
        suggested = "Data Analyst & BI Specialist" if "data analyst" in user_message.lower() else None
        return {
            "reply": (
                f"Based on your verified profile ({edu}) and goal ({target}), focus on building observable fundamentals "
                "and one documented project this week. Note that these suggestions are general educational guidance."
            ),
            "referenced_facts": [f"Education level: {edu}"],
            "suggested_next_actions": [
                "Review one missing skill in your Skill-Gap view",
                "Complete the next milestone on your roadmap",
            ],
            "suggested_target_career": suggested,
        }
