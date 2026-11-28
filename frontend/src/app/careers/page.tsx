"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { Bookmark, BookmarkCheck, GitCompare, Search } from "lucide-react";
import { AppShell } from "@/components/AppShell";
import { Badge, Button, Card, Input, Select, Skeleton } from "@/components/ui/primitives";
import { apiFetch } from "@/lib/api";
import type { CareerCategory, CareerProfile } from "@/lib/types";

export default function CareersPage() {
  const [categories, setCategories] = useState<CareerCategory[]>([]);
  const [careers, setCareers] = useState<CareerProfile[]>([]);
  const [loading, setLoading] = useState(true);

  const [q, setQ] = useState("");
  const [category, setCategory] = useState("");
  const [eduLevel, setEduLevel] = useState("");
  const [compareSlugs, setCompareSlugs] = useState<string[]>([]);
  const [compared, setCompared] = useState<CareerProfile[] | null>(null);

  const loadCareers = async () => {
    setLoading(true);
    try {
      const params = new URLSearchParams();
      if (q) params.set("q", q);
      if (category) params.set("category", category);
      if (eduLevel) params.set("education_level", eduLevel);
      const [cats, list] = await Promise.all([
        apiFetch<CareerCategory[]>("/careers/categories"),
        apiFetch<CareerProfile[]>(`/careers?${params.toString()}`),
      ]);
      setCategories(cats);
      setCareers(list);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadCareers();
  }, [category, eduLevel]);

  const toggleSave = async (c: CareerProfile) => {
    if (c.is_saved) {
      await apiFetch(`/careers/saved/${c.slug}`, { method: "DELETE" });
    } else {
      await apiFetch("/careers/saved", {
        method: "POST",
        body: JSON.stringify({ career_slug: c.slug, career_title: c.title }),
      });
    }
    setCareers((prev) => prev.map((item) => (item.slug === c.slug ? { ...item, is_saved: !c.is_saved } : item)));
  };

  const toggleCompare = (slug: string) => {
    setCompareSlugs((prev) =>
      prev.includes(slug) ? prev.filter((s) => s !== slug) : prev.length < 3 ? [...prev, slug] : prev
    );
  };

  const runCompare = async () => {
    if (compareSlugs.length < 2) return;
    const rows = await apiFetch<CareerProfile[]>(`/careers/compare?slugs=${compareSlugs.join(",")}`);
    setCompared(rows);
  };

  return (
    <AppShell
      title="Career Exploration Catalog"
      subtitle="Browse curated Bangladesh and international career pathways independently of AI."
      actions={
        compareSlugs.length >= 2 ? (
          <Button onClick={runCompare}>
            <GitCompare className="h-4 w-4" /> Compare Selected ({compareSlugs.length})
          </Button>
        ) : undefined
      }
    >
      <div className="space-y-6">
        {/* Filters */}
        <Card className="p-4 grid sm:grid-cols-4 gap-3">
          <div className="sm:col-span-2 flex gap-2">
            <Input
              placeholder="Search careers or skills (e.g., Software, Accounting, Python)..."
              value={q}
              onChange={(e) => setQ(e.target.value)}
              onKeyDown={(e) => e.key === "Enter" && loadCareers()}
            />
            <Button variant="outline" onClick={loadCareers}>
              <Search className="h-4 w-4" />
            </Button>
          </div>
          <Select value={category} onChange={(e) => setCategory(e.target.value)}>
            <option value="">All Categories</option>
            {categories.map((cat) => (
              <option key={cat.slug} value={cat.slug}>{cat.name}</option>
            ))}
          </Select>
          <Select value={eduLevel} onChange={(e) => setEduLevel(e.target.value)}>
            <option value="">All Education Levels</option>
            <option value="SSC">SSC</option>
            <option value="HSC">HSC</option>
            <option value="Diploma">Diploma</option>
            <option value="Undergraduate">Undergraduate</option>
            <option value="Postgraduate">Postgraduate</option>
          </Select>
        </Card>

        {/* Side-by-side comparison drawer */}
        {compared && compared.length >= 2 && (
          <Card className="p-5 space-y-4 border-teal-300 bg-teal-50/30">
            <div className="flex items-center justify-between">
              <h2 className="text-base font-semibold text-slate-900">Side-by-Side Career Comparison</h2>
              <Button size="sm" variant="ghost" onClick={() => setCompared(null)}>Close</Button>
            </div>
            <div className="grid md:grid-cols-3 gap-4 text-xs">
              {compared.map((c) => (
                <div key={c.slug} className="rounded-xl bg-white border border-slate-200 p-4 space-y-2.5">
                  <h3 className="text-sm font-bold text-slate-900">{c.title}</h3>
                  <Badge tone="teal">{c.pathway_type}</Badge>
                  <p className="text-slate-600">{c.summary}</p>
                  <p><strong>Levels:</strong> {c.education_levels.join(", ")}</p>
                  <p><strong>Core Skills:</strong> {c.core_skills.join(", ")}</p>
                  <p><strong>Bangladesh Path:</strong> {c.bangladesh_pathways[0] || "—"}</p>
                  <p className="text-amber-800"><strong>Considerations:</strong> {c.challenges_and_considerations[0] || "—"}</p>
                </div>
              ))}
            </div>
          </Card>
        )}

        {/* Career Grid */}
        {loading ? (
          <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-4">
            {[1, 2, 3, 4, 5, 6].map((i) => <Skeleton key={i} className="h-52" />)}
          </div>
        ) : careers.length === 0 ? (
          <Card className="p-8 text-center text-sm text-slate-600">
            No careers matched your search filters.
          </Card>
        ) : (
          <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-4">
            {careers.map((c) => {
              const isSelectedCompare = compareSlugs.includes(c.slug);
              return (
                <Card key={c.slug} className="p-5 flex flex-col justify-between space-y-4">
                  <div className="space-y-2">
                    <div className="flex items-start justify-between gap-2">
                      <Badge tone="teal">{c.category_name || c.pathway_type}</Badge>
                      <button
                        onClick={() => toggleSave(c)}
                        title={c.is_saved ? "Remove bookmark" : "Save career"}
                        className="text-slate-500 hover:text-teal-700 cursor-pointer"
                      >
                        {c.is_saved ? (
                          <BookmarkCheck className="h-4 w-4 text-teal-700" />
                        ) : (
                          <Bookmark className="h-4 w-4" />
                        )}
                      </button>
                    </div>
                    <Link href={`/careers/${c.slug}`} className="block text-base font-semibold text-slate-900 hover:text-teal-700">
                      {c.title}
                    </Link>
                    <p className="text-xs text-slate-600 line-clamp-3">{c.summary}</p>
                    <div className="flex flex-wrap gap-1 pt-1">
                      {c.core_skills.slice(0, 4).map((sk) => (
                        <span key={sk} className="rounded bg-slate-100 px-2 py-0.5 text-[11px] text-slate-700">
                          {sk}
                        </span>
                      ))}
                    </div>
                  </div>

                  <div className="flex items-center justify-between pt-3 border-t border-slate-100">
                    <label className="inline-flex items-center gap-1.5 text-xs text-slate-600 cursor-pointer">
                      <input
                        type="checkbox"
                        checked={isSelectedCompare}
                        onChange={() => toggleCompare(c.slug)}
                      />
                      Compare
                    </label>
                    <Link href={`/careers/${c.slug}`} className="text-xs font-semibold text-teal-700 hover:underline">
                      View Details →
                    </Link>
                  </div>
                </Card>
              );
            })}
          </div>
        )}
      </div>
    </AppShell>
  );
}
