"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { useParams, useRouter } from "next/navigation";
import { ArrowLeft, Map, Target } from "lucide-react";
import { AppShell } from "@/components/AppShell";
import { Alert, Badge, Button, Card, Skeleton } from "@/components/ui/primitives";
import { apiFetch } from "@/lib/api";
import type { CareerProfile } from "@/lib/types";

export default function CareerDetailPage() {
  const params = useParams<{ slug: string }>();
  const router = useRouter();
  const [career, setCareer] = useState<CareerProfile | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!params?.slug) return;
    apiFetch<CareerProfile>(`/careers/${params.slug}`)
      .then(setCareer)
      .finally(() => setLoading(false));
  }, [params?.slug]);

  return (
    <AppShell
      title={career ? career.title : "Career Details"}
      subtitle={career?.category_name || undefined}
      actions={
        career ? (
          <div className="flex gap-2">
            <Button
              variant="outline"
              onClick={() =>
                router.push(`/skills?career=${encodeURIComponent(career.title)}&slug=${encodeURIComponent(career.slug)}`)
              }
            >
              <Target className="h-4 w-4" /> Analyze Skill Gap
            </Button>
            <Button
              onClick={() =>
                router.push(`/roadmap?career=${encodeURIComponent(career.title)}&slug=${encodeURIComponent(career.slug)}`)
              }
            >
              <Map className="h-4 w-4" /> Generate Roadmap
            </Button>
          </div>
        ) : undefined
      }
    >
      <div className="space-y-6">
        <Link href="/careers" className="inline-flex items-center gap-1.5 text-xs font-medium text-teal-700 hover:underline">
          <ArrowLeft className="h-3.5 w-3.5" /> Back to Career Catalog
        </Link>

        {loading ? (
          <Skeleton className="h-72 w-full" />
        ) : !career ? (
          <Alert tone="error">Career profile not found.</Alert>
        ) : (
          <div className="space-y-5">
            <Card className="p-6 space-y-3">
              <div className="flex flex-wrap gap-2">
                <Badge tone="teal">{career.pathway_type}</Badge>
                {career.education_levels.map((lvl) => (
                  <Badge key={lvl}>{lvl}</Badge>
                ))}
              </div>
              <p className="text-sm text-slate-700 leading-relaxed">{career.summary}</p>
              <p className="text-xs text-slate-500 border-t border-slate-100 pt-3">{career.data_notice}</p>
            </Card>

            <div className="grid md:grid-cols-2 gap-5">
              <Card className="p-5 space-y-2.5">
                <h2 className="text-sm font-semibold text-slate-900">Typical Responsibilities</h2>
                <ul className="text-xs text-slate-700 space-y-1.5 list-disc pl-4">
                  {career.typical_responsibilities.map((r) => <li key={r}>{r}</li>)}
                </ul>
              </Card>

              <Card className="p-5 space-y-2.5">
                <h2 className="text-sm font-semibold text-slate-900">Required Qualifications</h2>
                <ul className="text-xs text-slate-700 space-y-1.5 list-disc pl-4">
                  {career.required_qualifications.map((r) => <li key={r}>{r}</li>)}
                </ul>
              </Card>

              <Card className="p-5 space-y-2.5">
                <h2 className="text-sm font-semibold text-slate-900">Bangladesh Study &amp; Entry Pathways</h2>
                <ul className="text-xs text-slate-700 space-y-1.5 list-disc pl-4">
                  {career.bangladesh_pathways.map((p) => <li key={p}>{p}</li>)}
                </ul>
              </Card>

              <Card className="p-5 space-y-2.5">
                <h2 className="text-sm font-semibold text-slate-900">International Pathways</h2>
                <ul className="text-xs text-slate-700 space-y-1.5 list-disc pl-4">
                  {career.international_pathways.map((p) => <li key={p}>{p}</li>)}
                </ul>
              </Card>

              <Card className="p-5 space-y-2.5">
                <h2 className="text-sm font-semibold text-slate-900">Core Skills &amp; Recommended Projects</h2>
                <div className="flex flex-wrap gap-1.5 mb-2">
                  {career.core_skills.map((s) => <Badge key={s} tone="teal">{s}</Badge>)}
                </div>
                <ul className="text-xs text-slate-700 space-y-1 list-disc pl-4">
                  {career.recommended_projects.map((p) => <li key={p}>{p}</li>)}
                </ul>
              </Card>

              <Card className="p-5 space-y-2.5">
                <h2 className="text-sm font-semibold text-slate-900">Progression &amp; Challenges</h2>
                <p className="text-xs text-slate-700">
                  <strong>Progression:</strong> {career.career_progression.join(" → ")}
                </p>
                <ul className="text-xs text-amber-800 space-y-1 list-disc pl-4 pt-1">
                  {career.challenges_and_considerations.map((ch) => <li key={ch}>{ch}</li>)}
                </ul>
              </Card>
            </div>
          </div>
        )}
      </div>
    </AppShell>
  );
}
