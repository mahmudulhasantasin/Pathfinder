"use client";

import React, { Suspense, useEffect, useState } from "react";
import { useSearchParams } from "next/navigation";
import { BookOpen, CheckCircle2, Circle, Clock, Map, Plus, RefreshCw } from "lucide-react";
import { AppShell } from "@/components/AppShell";
import { Alert, Badge, Button, Card, Input, Select, Skeleton, Textarea } from "@/components/ui/primitives";
import { apiFetch, ApiError } from "@/lib/api";
import type { CareerRoadmap, LearningResource, RoadmapMilestone } from "@/lib/types";

function RoadmapContent() {
  const searchParams = useSearchParams();
  const [roadmaps, setRoadmaps] = useState<CareerRoadmap[]>([]);
  const [resources, setResources] = useState<LearningResource[]>([]);
  const [loading, setLoading] = useState(true);
  const [generating, setGenerating] = useState(false);

  const [careerTitle, setCareerTitle] = useState(searchParams.get("career") || "Software Engineer");
  const [weeklyHours, setWeeklyHours] = useState("10");
  const [learningStyle, setLearningStyle] = useState("Hands-on projects");
  const [error, setError] = useState<string | null>(null);
  const [notice, setNotice] = useState<string | null>(null);

  // Custom milestone form
  const [showCustom, setShowCustom] = useState(false);
  const [customTitle, setCustomTitle] = useState("");
  const [customStage, setCustomStage] = useState("Practical projects");
  const [customExp, setCustomExp] = useState("");

  const loadData = async () => {
    try {
      const [rms, res] = await Promise.all([
        apiFetch<CareerRoadmap[]>("/roadmaps"),
        apiFetch<LearningResource[]>("/roadmaps/resources"),
      ]);
      setRoadmaps(rms);
      setResources(res);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  const activeRoadmap = roadmaps.find((r) => r.is_active) || roadmaps[0] || null;

  const generate = async () => {
    setGenerating(true);
    setError(null);
    setNotice(null);
    try {
      await apiFetch<CareerRoadmap>("/roadmaps/generate", {
        method: "POST",
        body: JSON.stringify({
          career_title: careerTitle,
          career_slug: searchParams.get("slug") || null,
          weekly_hours_target: Number(weeklyHours) || 10,
          learning_style: learningStyle,
        }),
      });
      setNotice(`Generated personalized roadmap for ${careerTitle}.`);
      await loadData();
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Could not generate roadmap.");
    } finally {
      setGenerating(false);
    }
  };

  const toggleMilestone = async (rmId: string, ms: RoadmapMilestone) => {
    const nextStatus =
      ms.status === "not_started"
        ? "in_progress"
        : ms.status === "in_progress"
        ? "completed"
        : "not_started";
    await apiFetch(`/roadmaps/${rmId}/milestones/${ms.id}`, {
      method: "PATCH",
      body: JSON.stringify({ status: nextStatus }),
    });
    await loadData();
  };

  const addCustom = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!activeRoadmap || !customTitle.trim()) return;
    await apiFetch(`/roadmaps/${activeRoadmap.id}/milestones`, {
      method: "POST",
      body: JSON.stringify({
        stage: customStage,
        title: customTitle.trim(),
        explanation: customExp.trim() || "Student-added custom milestone.",
      }),
    });
    setShowCustom(false);
    setCustomTitle("");
    setCustomExp("");
    await loadData();
  };

  const regenerateStage = async (stage: string) => {
    if (!activeRoadmap) return;
    setError(null);
    try {
      await apiFetch(`/roadmaps/${activeRoadmap.id}/regenerate-section`, {
        method: "POST",
        body: JSON.stringify({ stage }),
      });
      setNotice(`Refreshed "${stage}" milestones.`);
      await loadData();
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Could not regenerate section.");
    }
  };

  return (
    <AppShell
      title="Personalized Career Roadmap"
      subtitle="Step-by-step milestones adapted to your level, weekly hours, and budget."
    >
      <div className="space-y-6">
        {error && <Alert tone="error">{error}</Alert>}
        {notice && <Alert tone="success">{notice}</Alert>}

        {/* Generator Controls */}
        <Card className="p-5 space-y-3">
          <h2 className="text-base font-semibold text-slate-900">Generate or Switch Target Roadmap</h2>
          <div className="grid sm:grid-cols-4 gap-3">
            <Input
              className="sm:col-span-2"
              value={careerTitle}
              onChange={(e) => setCareerTitle(e.target.value)}
              placeholder="Target career (e.g., Software Engineer)"
            />
            <Input
              type="number"
              min={1}
              max={60}
              value={weeklyHours}
              onChange={(e) => setWeeklyHours(e.target.value)}
              placeholder="Hours/week"
            />
            <Select value={learningStyle} onChange={(e) => setLearningStyle(e.target.value)}>
              <option value="Hands-on projects">Hands-on projects</option>
              <option value="Structured textbooks & docs">Structured textbooks &amp; docs</option>
              <option value="Balanced mix">Balanced mix</option>
            </Select>
          </div>
          <div className="flex justify-end">
            <Button onClick={generate} disabled={generating}>
              <Map className="h-4 w-4" />
              {generating ? "Building Roadmap..." : "Generate Personalized Roadmap"}
            </Button>
          </div>
        </Card>

        {loading ? (
          <Skeleton className="h-64 w-full" />
        ) : !activeRoadmap ? (
          <Card className="p-8 text-center space-y-2">
            <Map className="h-8 w-8 text-slate-400 mx-auto" />
            <p className="text-sm font-semibold text-slate-900">No career roadmap created yet</p>
            <p className="text-xs text-slate-500">Enter your target career above and click Generate Personalized Roadmap.</p>
          </Card>
        ) : (
          <div className="space-y-5">
            <Card className="p-5 space-y-3">
              <div className="flex flex-wrap items-center justify-between gap-3">
                <div>
                  <h2 className="text-lg font-bold text-slate-900">{activeRoadmap.career_title}</h2>
                  <p className="text-sm text-slate-600 mt-0.5">{activeRoadmap.summary}</p>
                </div>
                <div className="text-right">
                  <span className="text-2xl font-bold text-teal-700">{activeRoadmap.completion_percentage}%</span>
                  <p className="text-xs text-slate-500">Completed</p>
                </div>
              </div>
              <div className="h-2 bg-slate-100 rounded-full overflow-hidden">
                <div
                  className="h-full bg-teal-700 transition-all"
                  style={{ width: `${activeRoadmap.completion_percentage}%` }}
                />
              </div>
              <div className="flex flex-wrap items-center justify-between gap-2 text-xs text-slate-500 pt-1">
                <span>{activeRoadmap.disclaimer}</span>
                <Button size="sm" variant="outline" onClick={() => setShowCustom(!showCustom)}>
                  <Plus className="h-3.5 w-3.5" /> Add Custom Milestone
                </Button>
              </div>
            </Card>

            {showCustom && (
              <Card className="p-4">
                <form onSubmit={addCustom} className="space-y-3">
                  <div className="grid sm:grid-cols-2 gap-3">
                    <Input placeholder="Milestone title" required value={customTitle} onChange={(e) => setCustomTitle(e.target.value)} />
                    <Select value={customStage} onChange={(e) => setCustomStage(e.target.value)}>
                      <option value="Foundation">Foundation</option>
                      <option value="Skill development">Skill development</option>
                      <option value="Practical projects">Practical projects</option>
                      <option value="Portfolio building">Portfolio building</option>
                      <option value="Internship or employment preparation">Internship or employment preparation</option>
                    </Select>
                  </div>
                  <Textarea rows={2} placeholder="Explanation / action steps" value={customExp} onChange={(e) => setCustomExp(e.target.value)} />
                  <div className="flex justify-end gap-2">
                    <Button type="button" variant="ghost" size="sm" onClick={() => setShowCustom(false)}>Cancel</Button>
                    <Button type="submit" size="sm">Add Milestone</Button>
                  </div>
                </form>
              </Card>
            )}

            {/* Milestones List */}
            <div className="space-y-3">
              {activeRoadmap.milestones.map((m) => (
                <Card key={m.id} className="p-5 space-y-3">
                  <div className="flex items-start justify-between gap-3">
                    <button
                      onClick={() => toggleMilestone(activeRoadmap.id, m)}
                      className="flex items-start gap-3 text-left cursor-pointer group"
                    >
                      {m.status === "completed" ? (
                        <CheckCircle2 className="h-5 w-5 text-emerald-600 shrink-0 mt-0.5" />
                      ) : m.status === "in_progress" ? (
                        <Clock className="h-5 w-5 text-amber-600 shrink-0 mt-0.5" />
                      ) : (
                        <Circle className="h-5 w-5 text-slate-300 group-hover:text-teal-600 shrink-0 mt-0.5" />
                      )}
                      <div>
                        <div className="flex flex-wrap items-center gap-2">
                          <Badge tone="teal">{m.stage}</Badge>
                          {m.is_custom && <Badge tone="indigo">Custom</Badge>}
                          {m.estimated_effort && <span className="text-xs text-slate-500">{m.estimated_effort}</span>}
                        </div>
                        <h3 className={`text-base font-semibold mt-1 ${m.status === "completed" ? "line-through text-slate-400" : "text-slate-900"}`}>
                          {m.title}
                        </h3>
                      </div>
                    </button>
                    <div className="flex items-center gap-2 shrink-0">
                      <Badge tone={m.status === "completed" ? "emerald" : m.status === "in_progress" ? "amber" : "neutral"}>
                        {m.status.replace("_", " ")}
                      </Badge>
                      <button
                        onClick={() => regenerateStage(m.stage)}
                        title={`Regenerate ${m.stage} stage`}
                        className="text-xs text-slate-500 hover:text-teal-700 p-1 cursor-pointer"
                      >
                        <RefreshCw className="h-3.5 w-3.5" />
                      </button>
                    </div>
                  </div>

                  <p className="text-sm text-slate-700 pl-8">{m.explanation}</p>
                  <div className="pl-8 grid sm:grid-cols-2 gap-3 text-xs text-slate-600">
                    <div>
                      <p className="font-semibold text-slate-800">Why it matters</p>
                      <p>{m.why_it_matters}</p>
                      <p className="font-semibold text-slate-800 mt-2">Completion Criteria</p>
                      <p>{m.completion_criteria}</p>
                    </div>
                    <div>
                      <p className="font-semibold text-slate-800">Recommended Activities</p>
                      <ul className="list-disc pl-4 space-y-0.5">
                        {m.recommended_activities.map((a, i) => <li key={i}>{a}</li>)}
                      </ul>
                    </div>
                  </div>
                </Card>
              ))}
            </div>
          </div>
        )}

        {/* Curated Trustworthy Learning Resources */}
        {resources.length > 0 && (
          <Card className="p-5 space-y-3">
            <div className="flex items-center gap-2">
              <BookOpen className="h-4 w-4 text-teal-700" />
              <h2 className="text-base font-semibold text-slate-900">Verified Official Learning Resources</h2>
            </div>
            <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-3 text-xs">
              {resources.map((res) => (
                <div key={res.id} className="rounded-lg border border-slate-200 p-3 space-y-1">
                  <p className="font-semibold text-slate-900">{res.title}</p>
                  <p className="text-slate-500">{res.provider} · {res.cost_note}</p>
                  <p className="text-slate-600">{res.description}</p>
                  {res.url && (
                    <a href={res.url} target="_blank" rel="noopener noreferrer" className="text-teal-700 font-medium hover:underline inline-block pt-1">
                      Open Official Resource ↗
                    </a>
                  )}
                </div>
              ))}
            </div>
          </Card>
        )}
      </div>
    </AppShell>
  );
}

export default function RoadmapPage() {
  return (
    <Suspense fallback={<div className="p-8 text-sm text-slate-500">Loading roadmap...</div>}>
      <RoadmapContent />
    </Suspense>
  );
}
