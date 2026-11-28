"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { CheckCircle2, HelpCircle, Info, Sparkles, Target } from "lucide-react";
import { AppShell } from "@/components/AppShell";
import { Alert, Badge, Button, Card, Skeleton, Textarea } from "@/components/ui/primitives";
import { apiFetch, ApiError } from "@/lib/api";
import type { CareerRecommendation } from "@/lib/types";

export default function RecommendationsPage() {
  const router = useRouter();
  const [recs, setRecs] = useState<CareerRecommendation[]>([]);
  const [loading, setLoading] = useState(true);
  const [generating, setGenerating] = useState(false);
  const [refinement, setRefinement] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [notice, setNotice] = useState<string | null>(null);

  const loadRecs = async () => {
    try {
      const list = await apiFetch<CareerRecommendation[]>("/careers/recommendations");
      setRecs(list);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadRecs();
  }, []);

  const generate = async () => {
    setGenerating(true);
    setError(null);
    setNotice(null);
    try {
      const created = await apiFetch<CareerRecommendation[]>("/careers/recommendations/generate", {
        method: "POST",
        body: JSON.stringify({ refinement_notes: refinement || null }),
      });
      setRecs(created);
      setNotice("Generated personalized career pathways from your verified profile.");
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Could not generate recommendations.");
    } finally {
      setGenerating(false);
    }
  };

  const selectGoal = async (rec: CareerRecommendation) => {
    await apiFetch(`/careers/recommendations/${rec.id}/select-goal`, { method: "POST" });
    setRecs((prev) => prev.map((r) => ({ ...r, is_selected_goal: r.id === rec.id })));
    setNotice(`Selected "${rec.career_title}" as your active target career goal.`);
  };

  return (
    <AppShell
      title="Personalized Career Recommendations"
      subtitle="Explainable pathways derived from your verified academic records, skills, interests, and constraints."
      actions={
        <Button onClick={generate} disabled={generating}>
          <Sparkles className="h-4 w-4" />
          {generating ? "Analyzing Profile with Gemini..." : "Generate Recommendations"}
        </Button>
      }
    >
      <div className="space-y-6">
        <Alert tone="info">
          <div className="flex items-start gap-2 text-xs">
            <Info className="h-4 w-4 text-teal-700 shrink-0 mt-0.5" />
            <span>
              Guidance Notice: These recommendations highlight pathways worth exploring based on your profile. They are general educational guidance—not guaranteed admissions, job offers, or live salary data.
            </span>
          </div>
        </Alert>

        {error && <Alert tone="error">{error}</Alert>}
        {notice && <Alert tone="success">{notice}</Alert>}

        <Card className="p-4 space-y-3">
          <label className="block text-xs font-semibold text-slate-700">
            Optional Refinement Focus (e.g., &ldquo;prefer low-cost paths in Dhaka&rdquo; or &ldquo;compare academic vs technical options&rdquo;)
          </label>
          <div className="flex flex-col sm:flex-row gap-2">
            <Textarea
              rows={2}
              value={refinement}
              onChange={(e) => setRefinement(e.target.value)}
              placeholder="Tell Gemini what matters most to you right now..."
            />
            <Button onClick={generate} disabled={generating} className="shrink-0">
              {generating ? "Generating..." : "Refine / Run"}
            </Button>
          </div>
        </Card>

        {loading ? (
          <div className="space-y-4">
            <Skeleton className="h-48 w-full" />
            <Skeleton className="h-48 w-full" />
          </div>
        ) : recs.length === 0 ? (
          <Card className="p-8 text-center space-y-3">
            <Sparkles className="h-8 w-8 text-teal-700 mx-auto" />
            <h2 className="text-base font-semibold text-slate-900">No AI recommendations generated yet</h2>
            <p className="text-xs text-slate-600 max-w-md mx-auto">
              Make sure you have added or verified at least one academic record, then click &ldquo;Generate Recommendations&rdquo; above—or browse the{" "}
              <Link href="/careers" className="text-teal-700 underline">Career Catalog</Link>.
            </p>
          </Card>
        ) : (
          <div className="space-y-4">
            {recs.map((rec) => (
              <Card key={rec.id} className={`p-5 space-y-4 ${rec.is_selected_goal ? "ring-2 ring-teal-600" : ""}`}>
                <div className="flex flex-col sm:flex-row sm:items-start justify-between gap-3">
                  <div>
                    <div className="flex flex-wrap items-center gap-2">
                      <h3 className="text-lg font-semibold text-slate-900">{rec.career_title}</h3>
                      <Badge tone="teal">{rec.pathway_type}</Badge>
                      <Badge tone={rec.evidence_level === "strong" ? "emerald" : "amber"}>
                        {rec.evidence_level} evidence
                      </Badge>
                      {rec.is_selected_goal && (
                        <Badge tone="emerald">
                          <CheckCircle2 className="h-3 w-3" /> Active Goal
                        </Badge>
                      )}
                    </div>
                    <p className="text-xs text-slate-500 mt-0.5">{rec.career_category}</p>
                  </div>
                  <div className="flex flex-wrap gap-2">
                    <Button size="sm" variant={rec.is_selected_goal ? "secondary" : "outline"} onClick={() => selectGoal(rec)}>
                      <Target className="h-3.5 w-3.5" /> {rec.is_selected_goal ? "Target Goal" : "Set as Goal"}
                    </Button>
                    <Button
                      size="sm"
                      variant="outline"
                      onClick={() =>
                        router.push(`/skills?career=${encodeURIComponent(rec.career_title)}&slug=${encodeURIComponent(rec.career_slug || "")}`)
                      }
                    >
                      Skill Gap
                    </Button>
                    <Button
                      size="sm"
                      onClick={() =>
                        router.push(`/roadmap?career=${encodeURIComponent(rec.career_title)}&slug=${encodeURIComponent(rec.career_slug || "")}`)
                      }
                    >
                      Build Roadmap
                    </Button>
                  </div>
                </div>

                <p className="text-sm text-slate-700 leading-relaxed">{rec.why_suitable}</p>

                <div className="grid md:grid-cols-3 gap-4 text-xs">
                  <div className="rounded-lg bg-slate-50 p-3 border border-slate-200">
                    <p className="font-semibold text-slate-900 mb-1.5">Supporting Qualifications &amp; Strengths</p>
                    <ul className="space-y-1 text-slate-600 list-disc pl-4">
                      {[...rec.relevant_qualifications, ...rec.relevant_strengths].map((item, i) => (
                        <li key={i}>{item}</li>
                      ))}
                    </ul>
                  </div>

                  <div className="rounded-lg bg-slate-50 p-3 border border-slate-200">
                    <p className="font-semibold text-slate-900 mb-1.5">Required vs Missing Skills</p>
                    <p className="text-slate-600">
                      <strong>Core:</strong> {rec.required_skills.join(", ") || "—"}
                    </p>
                    <p className="text-amber-800 mt-1.5">
                      <strong>To Develop:</strong> {rec.missing_skills.join(", ") || "None flagged"}
                    </p>
                  </div>

                  <div className="rounded-lg bg-slate-50 p-3 border border-slate-200">
                    <p className="font-semibold text-slate-900 mb-1.5">Next Steps &amp; Alternatives</p>
                    <ul className="space-y-1 text-slate-600 list-disc pl-4">
                      {rec.recommended_next_steps.map((s, i) => <li key={i}>{s}</li>)}
                    </ul>
                    {rec.alternative_paths.length > 0 && (
                      <p className="text-slate-500 mt-2">Alternatives: {rec.alternative_paths.join(" · ")}</p>
                    )}
                  </div>
                </div>

                {(rec.limitations_and_requirements.length > 0 || rec.follow_up_questions.length > 0) && (
                  <div className="text-xs text-slate-600 border-t border-slate-100 pt-3 flex flex-col sm:flex-row sm:items-center justify-between gap-2">
                    <span>
                      <strong>Limitations:</strong> {rec.limitations_and_requirements.join(" ")}
                    </span>
                    {rec.follow_up_questions.length > 0 && (
                      <span className="inline-flex items-center gap-1 text-teal-800">
                        <HelpCircle className="h-3.5 w-3.5" /> {rec.follow_up_questions[0]}
                      </span>
                    )}
                  </div>
                )}
              </Card>
            ))}
          </div>
        )}
      </div>
    </AppShell>
  );
}
