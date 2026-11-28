"use client";

import React, { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { ArrowLeft, ArrowRight, Check, GraduationCap, Info } from "lucide-react";
import { apiFetch, ApiError, getStoredToken } from "@/lib/api";
import type { StudentProfile } from "@/lib/types";
import { Alert, Button, Card, Input, Select, Skeleton, Textarea } from "@/components/ui/primitives";

const EDU_LEVELS = ["SSC / Dakhil", "HSC / Alim", "Diploma / Polytechnic", "Undergraduate (B.Sc./BBA/BA)", "Postgraduate / Master's", "Graduate Job Seeker"];
const BD_BOARDS = ["Dhaka Board", "Chattogram Board", "Rajshahi Board", "Sylhet Board", "Cumilla Board", "Jashore Board", "Dinajpur Board", "Barishal Board", "Mymensingh Board", "Bangladesh Technical Education Board (BTEB)", "Madrasah Board", "Public / Private University", "Other / International"];
const CAREER_FIELDS = ["Software & AI", "Data & Analytics", "Engineering & Hardware", "Business & Finance", "Healthcare & Life Sciences", "UI/UX & Design", "Academic Research", "Entrepreneurship"];

function parseTags(raw: string): string[] {
  return raw
    .split(",")
    .map((s) => s.trim())
    .filter(Boolean);
}

export default function OnboardingPage() {
  const router = useRouter();
  const [step, setStep] = useState(1);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const [educationLevel, setEducationLevel] = useState("HSC / Alim");
  const [boardOrInstitution, setBoardOrInstitution] = useState("");
  const [groupOrSubject, setGroupOrSubject] = useState("");
  const [country, setCountry] = useState("Bangladesh");
  const [preferredLanguage, setPreferredLanguage] = useState("English");
  const [interestsRaw, setInterestsRaw] = useState("");
  const [subjectsRaw, setSubjectsRaw] = useState("");
  const [skillsRaw, setSkillsRaw] = useState("");
  const [careerGoals, setCareerGoals] = useState("");
  const [preferredFields, setPreferredFields] = useState<string[]>([]);
  const [preferredLocation, setPreferredLocation] = useState("");
  const [budgetConstraint, setBudgetConstraint] = useState("");
  const [weeklyStudyHours, setWeeklyStudyHours] = useState("10");
  const [learningStyle, setLearningStyle] = useState("Hands-on projects");

  useEffect(() => {
    if (!getStoredToken()) {
      router.replace("/auth/login");
      return;
    }
    apiFetch<StudentProfile>("/profile")
      .then((p) => {
        if (p.current_education_level) setEducationLevel(p.current_education_level);
        if (p.board_or_institution) setBoardOrInstitution(p.board_or_institution);
        if (p.academic_group_or_subject) setGroupOrSubject(p.academic_group_or_subject);
        if (p.country) setCountry(p.country);
        if (p.preferred_language) setPreferredLanguage(p.preferred_language);
        if (p.interests?.length) setInterestsRaw(p.interests.join(", "));
        if (p.favorite_subjects?.length) setSubjectsRaw(p.favorite_subjects.join(", "));
        if (p.career_goals) setCareerGoals(p.career_goals);
        if (p.preferred_career_fields?.length) setPreferredFields(p.preferred_career_fields);
        if (p.preferred_location) setPreferredLocation(p.preferred_location);
        if (p.budget_constraint) setBudgetConstraint(p.budget_constraint);
        if (p.weekly_study_hours) setWeeklyStudyHours(String(p.weekly_study_hours));
        if (p.preferred_learning_style) setLearningStyle(p.preferred_learning_style);
        if (p.onboarding_step >= 1 && p.onboarding_step <= 5) setStep(p.onboarding_step);
      })
      .catch(() => router.replace("/auth/login"))
      .finally(() => setLoading(false));
  }, [router]);

  const toggleField = (field: string) => {
    setPreferredFields((prev) =>
      prev.includes(field) ? prev.filter((x) => x !== field) : [...prev, field]
    );
  };

  const saveStep = async (nextStep: number, complete = false) => {
    setSaving(true);
    setError(null);
    try {
      await apiFetch("/profile", {
        method: "PUT",
        body: JSON.stringify({
          current_education_level: educationLevel,
          board_or_institution: boardOrInstitution || null,
          academic_group_or_subject: groupOrSubject || null,
          country,
          preferred_language: preferredLanguage,
          interests: parseTags(interestsRaw),
          favorite_subjects: parseTags(subjectsRaw),
          initial_skills: parseTags(skillsRaw),
          career_goals: careerGoals || null,
          preferred_career_fields: preferredFields,
          preferred_location: preferredLocation || null,
          budget_constraint: budgetConstraint || null,
          weekly_study_hours: weeklyStudyHours ? Number(weeklyStudyHours) : null,
          preferred_learning_style: learningStyle || null,
          onboarding_step: nextStep,
          onboarding_completed: complete,
        }),
      });
      if (complete) {
        router.push("/documents");
      } else {
        setStep(nextStep);
      }
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Could not save onboarding progress.");
    } finally {
      setSaving(false);
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-slate-50 flex items-center justify-center p-4">
        <Card className="w-full max-w-2xl p-8 space-y-4">
          <Skeleton className="h-6 w-48" />
          <Skeleton className="h-4 w-full" />
          <Skeleton className="h-40 w-full" />
        </Card>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-slate-50 py-10 px-4">
      <div className="max-w-2xl mx-auto space-y-6">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2 text-teal-700 font-semibold text-sm">
            <GraduationCap className="h-5 w-5" /> PathFinder BD Setup
          </div>
          <span className="text-xs font-medium text-slate-600">Step {step} of 5</span>
        </div>

        {/* Progress Bar */}
        <div className="h-2 w-full rounded-full bg-slate-200 overflow-hidden">
          <div
            className="h-full bg-teal-700 transition-all duration-300"
            style={{ width: `${(step / 5) * 100}%` }}
          />
        </div>

        <Card className="p-6 sm:p-8 space-y-6">
          {error && <Alert tone="error">{error}</Alert>}

          {step === 1 && (
            <div className="space-y-4">
              <div>
                <h1 className="text-xl font-bold text-slate-900">Your current academic stage</h1>
                <p className="text-sm text-slate-600 mt-1">
                  This helps us tailor eligibility guidance for Bangladesh and international pathways.
                </p>
              </div>
              <div>
                <label className="block text-xs font-medium text-slate-700 mb-1">Current Education Level</label>
                <Select value={educationLevel} onChange={(e) => setEducationLevel(e.target.value)}>
                  {EDU_LEVELS.map((l) => <option key={l} value={l}>{l}</option>)}
                </Select>
              </div>
              <div>
                <label className="block text-xs font-medium text-slate-700 mb-1">Education Board or Institution</label>
                <Select
                  value={BD_BOARDS.includes(boardOrInstitution) ? boardOrInstitution : ""}
                  onChange={(e) => setBoardOrInstitution(e.target.value)}
                >
                  <option value="">Select board or enter below...</option>
                  {BD_BOARDS.map((b) => <option key={b} value={b}>{b}</option>)}
                </Select>
                <Input
                  className="mt-2"
                  placeholder="Or type your college / university name (e.g., Notre Dame College, BUET)"
                  value={boardOrInstitution}
                  onChange={(e) => setBoardOrInstitution(e.target.value)}
                />
              </div>
              <div>
                <label className="block text-xs font-medium text-slate-700 mb-1">Academic Group, Department, or Major</label>
                <Input
                  placeholder="e.g., Science, Business Studies, Humanities, CSE, EEE"
                  value={groupOrSubject}
                  onChange={(e) => setGroupOrSubject(e.target.value)}
                />
              </div>
            </div>
          )}

          {step === 2 && (
            <div className="space-y-4">
              <div>
                <h1 className="text-xl font-bold text-slate-900">Location &amp; language preference</h1>
                <p className="text-sm text-slate-600 mt-1">
                  We support Bangladesh-specific education systems while remaining open to international goals.
                </p>
              </div>
              <div>
                <label className="block text-xs font-medium text-slate-700 mb-1">Country</label>
                <Input value={country} onChange={(e) => setCountry(e.target.value)} placeholder="Bangladesh" />
              </div>
              <div>
                <label className="block text-xs font-medium text-slate-700 mb-1">Preferred Guidance Language</label>
                <Select value={preferredLanguage} onChange={(e) => setPreferredLanguage(e.target.value)}>
                  <option value="English">English</option>
                  <option value="Bangla">Bangla / Bilingual</option>
                </Select>
              </div>
            </div>
          )}

          {step === 3 && (
            <div className="space-y-4">
              <div>
                <h1 className="text-xl font-bold text-slate-900">Subjects, interests &amp; current skills</h1>
                <p className="text-sm text-slate-600 mt-1">
                  Separate items with commas. You can add or update skills anytime.
                </p>
              </div>
              <div>
                <label className="block text-xs font-medium text-slate-700 mb-1">Favorite Subjects</label>
                <Input
                  placeholder="e.g., Higher Mathematics, Physics, ICT, Economics"
                  value={subjectsRaw}
                  onChange={(e) => setSubjectsRaw(e.target.value)}
                />
              </div>
              <div>
                <label className="block text-xs font-medium text-slate-700 mb-1">Personal Interests</label>
                <Input
                  placeholder="e.g., Building apps, Problem solving, Data, Design, Healthcare"
                  value={interestsRaw}
                  onChange={(e) => setInterestsRaw(e.target.value)}
                />
              </div>
              <div>
                <label className="block text-xs font-medium text-slate-700 mb-1">Skills You Already Practice (Optional)</label>
                <Input
                  placeholder="e.g., Python, Excel, HTML/CSS, Communication"
                  value={skillsRaw}
                  onChange={(e) => setSkillsRaw(e.target.value)}
                />
              </div>
            </div>
          )}

          {step === 4 && (
            <div className="space-y-4">
              <div>
                <h1 className="text-xl font-bold text-slate-900">Career goals &amp; fields of interest</h1>
                <p className="text-sm text-slate-600 mt-1">
                  It is completely fine if you are still exploring—select any areas that sound appealing.
                </p>
              </div>
              <div>
                <label className="block text-xs font-medium text-slate-700 mb-2">Preferred Career Fields</label>
                <div className="flex flex-wrap gap-2">
                  {CAREER_FIELDS.map((field) => {
                    const active = preferredFields.includes(field);
                    return (
                      <button
                        type="button"
                        key={field}
                        onClick={() => toggleField(field)}
                        className={`rounded-full px-3 py-1.5 text-xs font-medium border transition-colors cursor-pointer ${
                          active
                            ? "bg-teal-700 text-white border-teal-700"
                            : "bg-white text-slate-700 border-slate-300 hover:bg-slate-50"
                        }`}
                      >
                        {field}
                      </button>
                    );
                  })}
                </div>
              </div>
              <div>
                <label className="block text-xs font-medium text-slate-700 mb-1">Describe Your Career Goals or Questions (Optional)</label>
                <Textarea
                  rows={3}
                  placeholder="e.g., I finished HSC Science and want to know whether to pursue CSE, Data Analytics, or an applied diploma."
                  value={careerGoals}
                  onChange={(e) => setCareerGoals(e.target.value)}
                />
              </div>
            </div>
          )}

          {step === 5 && (
            <div className="space-y-4">
              <div>
                <h1 className="text-xl font-bold text-slate-900">Study schedule &amp; optional constraints</h1>
                <p className="text-sm text-slate-600 mt-1">
                  All questions on this step are optional and editable later.
                </p>
              </div>
              <div className="rounded-lg bg-slate-50 border border-slate-200 p-3 text-xs text-slate-600 flex items-start gap-2">
                <Info className="h-4 w-4 text-teal-700 shrink-0 mt-0.5" />
                <span>
                  Why we ask: Budget and weekly study hours help our roadmap avoid suggesting unrealistic timelines or expensive paid programs when free/low-cost options fit better.
                </span>
              </div>
              <div>
                <label className="block text-xs font-medium text-slate-700 mb-1">Preferred Study or Work Location (Optional)</label>
                <Input
                  placeholder="e.g., Dhaka, Chattogram, Remote, or Study Abroad"
                  value={preferredLocation}
                  onChange={(e) => setPreferredLocation(e.target.value)}
                />
              </div>
              <div>
                <label className="block text-xs font-medium text-slate-700 mb-1">Education Budget Constraint (Optional)</label>
                <Input
                  placeholder="e.g., Free/low-cost resources only, Public university budget, Flexible"
                  value={budgetConstraint}
                  onChange={(e) => setBudgetConstraint(e.target.value)}
                />
              </div>
              <div className="grid sm:grid-cols-2 gap-4">
                <div>
                  <label className="block text-xs font-medium text-slate-700 mb-1">Weekly Study Hours</label>
                  <Input
                    type="number"
                    min={1}
                    max={70}
                    value={weeklyStudyHours}
                    onChange={(e) => setWeeklyStudyHours(e.target.value)}
                  />
                </div>
                <div>
                  <label className="block text-xs font-medium text-slate-700 mb-1">Preferred Learning Style</label>
                  <Select value={learningStyle} onChange={(e) => setLearningStyle(e.target.value)}>
                    <option value="Hands-on projects">Hands-on projects</option>
                    <option value="Structured textbooks & docs">Structured textbooks &amp; docs</option>
                    <option value="Video lectures + practice">Video lectures + practice</option>
                    <option value="Balanced mix">Balanced mix</option>
                  </Select>
                </div>
              </div>
            </div>
          )}

          {/* Footer Navigation */}
          <div className="flex flex-wrap items-center justify-between gap-3 pt-4 border-t border-slate-200">
            <div>
              {step > 1 && (
                <Button variant="outline" onClick={() => setStep(step - 1)} disabled={saving}>
                  <ArrowLeft className="h-4 w-4" /> Back
                </Button>
              )}
            </div>
            <div className="flex items-center gap-2">
              {step < 5 ? (
                <>
                  <Button variant="ghost" onClick={() => saveStep(step + 1, false)} disabled={saving}>
                    Skip
                  </Button>
                  <Button onClick={() => saveStep(step + 1, false)} disabled={saving}>
                    {saving ? "Saving..." : "Save & Continue"} <ArrowRight className="h-4 w-4" />
                  </Button>
                </>
              ) : (
                <Button onClick={() => saveStep(5, true)} disabled={saving}>
                  <Check className="h-4 w-4" /> {saving ? "Finishing..." : "Complete & Upload Documents"}
                </Button>
              )}
            </div>
          </div>
        </Card>
      </div>
    </div>
  );
}
