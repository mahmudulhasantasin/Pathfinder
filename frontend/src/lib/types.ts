export interface User {
  id: string;
  full_name: string;
  email: string;
  is_active: boolean;
  email_verified: boolean;
  created_at: string;
}

export interface StudentProfile {
  id: string;
  user_id: string;
  full_name?: string | null;
  email?: string | null;
  current_education_level?: string | null;
  board_or_institution?: string | null;
  academic_group_or_subject?: string | null;
  country: string;
  preferred_language: string;
  interests: string[];
  favorite_subjects: string[];
  career_goals?: string | null;
  preferred_career_fields: string[];
  preferred_location?: string | null;
  budget_constraint?: string | null;
  weekly_study_hours?: number | null;
  preferred_learning_style?: string | null;
  projects: Array<{ title: string; description?: string; skills_used?: string[]; url?: string }>;
  manual_certifications: Array<{ name: string; issuing_organization?: string; completion_date?: string }>;
  target_career_title?: string | null;
  onboarding_step: number;
  onboarding_completed: boolean;
  completion_percentage: number;
  updated_at: string;
}

export interface ExtractedFieldValue {
  value: string | number | null;
  confidence: number;
  source_document_id?: string | null;
  page_number?: number | null;
}

export interface SubjectGrade {
  subject: string;
  grade?: string | null;
  marks?: string | null;
  confidence?: number | null;
}

export interface UploadedDocument {
  id: string;
  original_filename: string;
  mime_type: string;
  file_size_bytes: number;
  page_count: number;
  document_category_hint?: string | null;
  status: "uploaded" | "queued" | "processing" | "needs_review" | "verified" | "failed";
  error_message?: string | null;
  created_at: string;
  updated_at: string;
  latest_ocr_job?: {
    id: string;
    provider: string;
    status: string;
    attempt_count: number;
    average_confidence?: number | null;
    error_message?: string | null;
  } | null;
  extracted_record?: {
    id: string;
    document_type: string;
    overall_confidence: number;
    requires_manual_review: boolean;
    review_reason?: string | null;
    extracted_fields: Record<string, ExtractedFieldValue>;
    subject_grades: SubjectGrade[];
    review_status: string;
  } | null;
}

export interface VerifiedAcademicRecord {
  id: string;
  user_id: string;
  source_document_id?: string | null;
  data_source: "ocr_extracted" | "student_confirmed" | "student_entered";
  document_type: string;
  student_name?: string | null;
  institution?: string | null;
  education_level?: string | null;
  board?: string | null;
  group_or_subject?: string | null;
  examination_name?: string | null;
  passing_year?: number | null;
  gpa_or_cgpa?: string | null;
  gpa_scale?: string | null;
  total_marks?: string | null;
  subject_grades: SubjectGrade[];
  degree_title?: string | null;
  major_or_specialization?: string | null;
  academic_achievements: string[];
  certificate_name?: string | null;
  issuing_organization?: string | null;
  completion_date?: string | null;
  notes?: string | null;
  verified_at: string;
}

export interface CareerCategory {
  id: string;
  slug: string;
  name: string;
  description?: string | null;
}

export interface CareerProfile {
  id: string;
  slug: string;
  title: string;
  category_slug?: string | null;
  category_name?: string | null;
  pathway_type: string;
  summary: string;
  typical_responsibilities: string[];
  education_levels: string[];
  required_qualifications: string[];
  bangladesh_pathways: string[];
  international_pathways: string[];
  core_skills: string[];
  recommended_projects: string[];
  relevant_certifications: string[];
  career_progression: string[];
  challenges_and_considerations: string[];
  interest_tags: string[];
  data_notice: string;
  is_saved: boolean;
}

export interface CareerRecommendation {
  id: string;
  batch_id: string;
  career_slug?: string | null;
  career_title: string;
  career_category: string;
  pathway_type: string;
  why_suitable: string;
  relevant_qualifications: string[];
  relevant_strengths: string[];
  required_skills: string[];
  missing_skills: string[];
  recommended_next_steps: string[];
  alternative_paths: string[];
  evidence_level: string;
  limitations_and_requirements: string[];
  follow_up_questions: string[];
  is_selected_goal: boolean;
  ai_provider: string;
  model_used?: string | null;
  created_at: string;
}

export interface StudentSkill {
  id: string;
  skill_id: string;
  skill_name: string;
  category: string;
  status: "not_started" | "learning" | "practiced" | "completed";
  proficiency_level: "beginner" | "intermediate" | "advanced";
  source: string;
  notes?: string | null;
  updated_at: string;
}

export interface SkillGapAnalysis {
  id: string;
  career_title: string;
  career_slug?: string | null;
  methodology_explanation: string;
  existing_relevant_skills: Array<{ skill: string; evidence: string }>;
  skills_to_improve: Array<{ skill: string; current_state: string; why_needed: string }>;
  missing_skills: Array<{
    skill: string;
    priority: string;
    estimated_learning_effort?: string;
    why_needed: string;
  }>;
  learning_priorities: string[];
  suggested_projects: Array<{ title: string; description: string; skills_practiced: string[] }>;
  limitations_note: string;
  created_at: string;
}

export interface RoadmapMilestone {
  id: string;
  roadmap_id: string;
  order_index: number;
  stage: string;
  title: string;
  explanation: string;
  why_it_matters: string;
  required_skills: string[];
  recommended_activities: string[];
  suggested_resources: Array<{ title: string; type?: string; note?: string }>;
  estimated_effort?: string | null;
  prerequisites: string[];
  completion_criteria: string;
  status: "not_started" | "in_progress" | "completed";
  is_custom: boolean;
  completed_at?: string | null;
}

export interface CareerRoadmap {
  id: string;
  career_title: string;
  career_slug?: string | null;
  summary: string;
  weekly_hours_target?: number | null;
  budget_context?: string | null;
  learning_style?: string | null;
  disclaimer: string;
  is_active: boolean;
  completion_percentage: number;
  milestones: RoadmapMilestone[];
  created_at: string;
  updated_at: string;
}

export interface LearningResource {
  id: string;
  title: string;
  provider: string;
  resource_type: string;
  url?: string | null;
  skill_tags: string[];
  career_slugs: string[];
  cost_note: string;
  description?: string | null;
}

export interface ChatMessage {
  id: string;
  conversation_id: string;
  role: "user" | "assistant";
  content: string;
  structured_metadata: {
    referenced_facts?: string[];
    suggested_next_actions?: string[];
    suggested_target_career?: string | null;
  };
  created_at: string;
}

export interface ChatConversation {
  id: string;
  title: string;
  created_at: string;
  updated_at: string;
  messages: ChatMessage[];
}

export interface DashboardSummary {
  profile_completion: number;
  onboarding_completed: boolean;
  target_career_title?: string | null;
  verified_records_count: number;
  documents_summary: {
    total: number;
    verified: number;
    needs_review: number;
    processing: number;
    failed: number;
  };
  skills_summary: {
    total: number;
    not_started: number;
    learning: number;
    practiced: number;
    completed: number;
  };
  recommendations_count: number;
  saved_careers_count: number;
  active_roadmap_summary?: {
    id: string;
    career_title: string;
    total_milestones: number;
    completed_milestones: number;
    completion_percentage: number;
  } | null;
  upcoming_milestones: Array<{
    id: string;
    stage: string;
    title: string;
    status: string;
    estimated_effort?: string | null;
  }>;
  unread_notifications_count: number;
  recent_activities: Array<{ type: string; title: string; timestamp: string }>;
  ai_configured: boolean;
  ocr_provider: string;
}

export interface NotificationItem {
  id: string;
  title: string;
  message: string;
  category: string;
  action_url?: string | null;
  is_read: boolean;
  created_at: string;
}
