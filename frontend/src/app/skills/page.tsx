"use client";

import React, { Suspense, useEffect, useState } from "react";
import { useSearchParams } from "next/navigation";
import { Plus, Target, Trash2 } from "lucide-react";
import { AppShell } from "@/components/AppShell";
import { Alert, Badge, Button, Card, Input, Select, Skeleton } from "@/components/ui/primitives";
import { apiFetch, ApiError } from "@/lib/api";
import type { SkillGapAnalysis, StudentSkill } from "@/lib/types";

function SkillsContent() {
  const searchParams = useSearchParams();
  const [skills, setSkills] = useState<StudentSkill[]>([]);
  const [analyses, setAnalyses] = useState<SkillGapAnalysis[]>([]);
  const [loading, setLoading] = useState(true);
  const [analyzing, setAnalyzing] = useState(false);

  const [newSkillName, setNewSkillName] = useState("");
  const [newSkillStatus, setNewSkillStatus] = useState<"not_started" | "learning" | "practiced" | "completed">("learning");
  const [targetCareer, setTargetCareer] = useState(searchParams.get("career") || "Software Engineer");
  const [targetSlug] = useState(searchParams.get("slug") || "");
  const [error, setError] = useState<string | null>(null);

  const loadAll = async () => {
    try {
      const [sk, ga] = await Promise.all([
        apiFetch<StudentSkill[]>("/skills"),
        apiFetch<SkillGapAnalysis[]>("/skills/gap-analyses"),
      ]);
      setSkills(sk);
      setAnalyses(ga);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadAll();
  }, []);

  const addSkill = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!newSkillName.trim()) return;
    await apiFetch("/skills", {
      method: "POST",
      body: JSON.stringify({
        skill_name: newSkillName.trim(),
        status: newSkillStatus,
        proficiency_level: "beginner",
      }),
    });
    setNewSkillName("");
    await loadAll();
  };

  const updateSkillStatus = async (id: string, status: StudentSkill["status"]) => {
    const updated = await apiFetch<StudentSkill>(`/skills/${id}`, {
      method: "PATCH",
      body: JSON.stringify({ status }),
    });
    setSkills((prev) => prev.map((s) => (s.id === id ? updated : s)));
  };

  const deleteSkill = async (id: string) => {
    await apiFetch(`/skills/${id}`, { method: "DELETE" });
    setSkills((prev) => prev.filter((s) => s.id !== id));
  };

  const runGapAnalysis = async () => {
    setAnalyzing(true);
    setError(null);
    try {
      const res = await apiFetch<SkillGapAnalysis>("/skills/gap-analyses", {
        method: "POST",
        body: JSON.stringify({
          career_title: targetCareer,
          career_slug: targetSlug || null,
        }),
      });
      setAnalyses((prev) => [res, ...prev]);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Could not run skill-gap analysis.");
    } finally {
      setAnalyzing(false);
    }
  };

  const latest = analyses[0];

  return (
    <AppShell
      title="Skills & Skill-Gap Analysis"
      subtitle="Track your skill progress and compare your verified profile against any target career."
    >
      <div className="space-y-6">
        {error && <Alert tone="error">{error}</Alert>}

        {/* Run Skill Gap Analysis */}
        <Card className="p-5 space-y-3">
          <h2 className="text-base font-semibold text-slate-900">Run Skill-Gap Comparison</h2>
          <div className="flex flex-col sm:flex-row gap-2.5">
            <Input
              value={targetCareer}
              onChange={(e) => setTargetCareer(e.target.value)}
              placeholder="Target career title (e.g., Software Engineer, Data Analyst)"
            />
            <Button onClick={runGapAnalysis} disabled={analyzing} className="shrink-0">
              <Target className="h-4 w-4" />
              {analyzing ? "Comparing..." : "Analyze Skill Gap"}
            </Button>
          </div>
          <p className="text-xs text-slate-500">
            Note: Skill-gap comparisons are AI-assisted qualitative comparisons against general role expectations, not standardized psychometric scores.
          </p>
        </Card>

        {latest && (
          <Card className="p-5 space-y-4">
            <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-200 pb-3">
              <div>
                <h3 className="text-base font-semibold text-slate-900">
                  Latest Analysis: {latest.career_title}
                </h3>
                <p className="text-xs text-slate-600 mt-0.5">{latest.methodology_explanation}</p>
              </div>
              <Badge tone="teal">{new Date(latest.created_at).toLocaleDateString()}</Badge>
            </div>

            <div className="grid md:grid-cols-3 gap-4 text-xs">
              <div className="rounded-lg border border-emerald-200 bg-emerald-50/40 p-3.5 space-y-2">
                <p className="font-semibold text-emerald-900">Existing Relevant Skills</p>
                {latest.existing_relevant_skills.length > 0 ? (
                  latest.existing_relevant_skills.map((item, i) => (
                    <div key={i} className="bg-white rounded p-2 border border-emerald-100">
                      <p className="font-medium text-slate-900">{item.skill}</p>
                      <p className="text-slate-600">{item.evidence}</p>
                    </div>
                  ))
                ) : (
                  <p className="text-slate-600">None recorded yet—add skills below if you already know some.</p>
                )}
              </div>

              <div className="rounded-lg border border-amber-200 bg-amber-50/40 p-3.5 space-y-2">
                <p className="font-semibold text-amber-900">Skills to Strengthen</p>
                {latest.skills_to_improve.map((item, i) => (
                  <div key={i} className="bg-white rounded p-2 border border-amber-100">
                    <p className="font-medium text-slate-900">{item.skill}</p>
                    <p className="text-slate-600">{item.why_needed}</p>
                  </div>
                ))}
              </div>

              <div className="rounded-lg border border-rose-200 bg-rose-50/40 p-3.5 space-y-2">
                <p className="font-semibold text-rose-900">Missing Skills &amp; Effort</p>
                {latest.missing_skills.map((item, i) => (
                  <div key={i} className="bg-white rounded p-2 border border-rose-100">
                    <div className="flex items-center justify-between">
                      <p className="font-medium text-slate-900">{item.skill}</p>
                      <Badge tone="rose">{item.priority}</Badge>
                    </div>
                    <p className="text-slate-600 mt-0.5">{item.why_needed}</p>
                    {item.estimated_learning_effort && (
                      <p className="text-slate-500 mt-0.5">Est. effort: {item.estimated_learning_effort}</p>
                    )}
                  </div>
                ))}
              </div>
            </div>

            {latest.suggested_projects.length > 0 && (
              <div className="border-t border-slate-200 pt-3">
                <p className="text-xs font-semibold text-slate-800 mb-2">Suggested Practice Projects</p>
                <div className="grid sm:grid-cols-2 gap-3 text-xs">
                  {latest.suggested_projects.map((p, i) => (
                    <div key={i} className="rounded-lg border border-slate-200 p-3">
                      <p className="font-semibold text-slate-900">{p.title}</p>
                      <p className="text-slate-600 mt-1">{p.description}</p>
                    </div>
                  ))}
                </div>
              </div>
            )}
            <p className="text-[11px] text-slate-500">{latest.limitations_note}</p>
          </Card>
        )}

        {/* Interactive Skill Tracker */}
        <Card className="p-5 space-y-4">
          <h2 className="text-base font-semibold text-slate-900">Your Tracked Skills</h2>

          <form onSubmit={addSkill} className="flex flex-col sm:flex-row gap-2.5">
            <Input
              placeholder="Add a skill (e.g., Python, SQL, Public Speaking)..."
              value={newSkillName}
              onChange={(e) => setNewSkillName(e.target.value)}
            />
            <Select
              className="sm:w-44"
              value={newSkillStatus}
              onChange={(e) => setNewSkillStatus(e.target.value as StudentSkill["status"])}
            >
              <option value="not_started">Not started</option>
              <option value="learning">Learning</option>
              <option value="practiced">Practiced</option>
              <option value="completed">Completed</option>
            </Select>
            <Button type="submit" className="shrink-0">
              <Plus className="h-4 w-4" /> Add Skill
            </Button>
          </form>

          {loading ? (
            <Skeleton className="h-32 w-full" />
          ) : skills.length === 0 ? (
            <p className="text-xs text-slate-500">No skills added yet.</p>
          ) : (
            <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-3">
              {skills.map((sk) => (
                <div key={sk.id} className="rounded-xl border border-slate-200 p-3.5 space-y-2">
                  <div className="flex items-start justify-between gap-2">
                    <div>
                      <p className="text-sm font-semibold text-slate-900">{sk.skill_name}</p>
                      <p className="text-[11px] text-slate-500">{sk.source.replace("_", " ")}</p>
                    </div>
                    <button onClick={() => deleteSkill(sk.id)} className="text-slate-400 hover:text-rose-600 cursor-pointer">
                      <Trash2 className="h-3.5 w-3.5" />
                    </button>
                  </div>
                  <Select
                    value={sk.status}
                    onChange={(e) => updateSkillStatus(sk.id, e.target.value as StudentSkill["status"])}
                  >
                    <option value="not_started">Not started</option>
                    <option value="learning">Learning</option>
                    <option value="practiced">Practiced</option>
                    <option value="completed">Completed</option>
                  </Select>
                </div>
              ))}
            </div>
          )}
        </Card>
      </div>
    </AppShell>
  );
}

export default function SkillsPage() {
  return (
    <Suspense fallback={<div className="p-8 text-sm text-slate-500">Loading skills...</div>}>
      <SkillsContent />
    </Suspense>
  );
}
