"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import {
  Bell,
  CheckCircle2,
  Compass,
  FileText,
  Map,
  MessageSquare,
  Sparkles,
  Upload,
  UserCheck,
} from "lucide-react";
import {
  Bar,
  BarChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { AppShell } from "@/components/AppShell";
import { Alert, Badge, Card, Skeleton } from "@/components/ui/primitives";
import { apiFetch } from "@/lib/api";
import type { DashboardSummary, NotificationItem } from "@/lib/types";

export default function DashboardPage() {
  const [summary, setSummary] = useState<DashboardSummary | null>(null);
  const [notifications, setNotifications] = useState<NotificationItem[]>([]);
  const [loading, setLoading] = useState(true);

  const loadData = async () => {
    try {
      const [sum, notifs] = await Promise.all([
        apiFetch<DashboardSummary>("/progress/dashboard"),
        apiFetch<NotificationItem[]>("/progress/notifications"),
      ]);
      setSummary(sum);
      setNotifications(notifs);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  const markRead = async (id: string) => {
    await apiFetch(`/progress/notifications/${id}/read`, { method: "POST" });
    setNotifications((prev) => prev.map((n) => (n.id === id ? { ...n, is_read: true } : n)));
  };

  const skillChartData = summary
    ? [
        { stage: "Not Started", count: summary.skills_summary.not_started },
        { stage: "Learning", count: summary.skills_summary.learning },
        { stage: "Practiced", count: summary.skills_summary.practiced },
        { stage: "Completed", count: summary.skills_summary.completed },
      ]
    : [];

  return (
    <AppShell
      title="Student Dashboard"
      subtitle="Your verified academic progress, active career target, and next actionable steps."
      actions={
        <Link
          href="/documents"
          className="inline-flex items-center gap-2 rounded-lg bg-teal-700 px-4 py-2 text-sm font-medium text-white hover:bg-teal-800"
        >
          <Upload className="h-4 w-4" /> Upload Document
        </Link>
      }
    >
      {loading ? (
        <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-4">
          {[1, 2, 3, 4].map((i) => <Skeleton key={i} className="h-28" />)}
        </div>
      ) : summary ? (
        <div className="space-y-6">
          {!summary.ai_configured && (
            <Alert tone="warning" title="Gemini API Key Not Yet Configured">
              Document uploads, local OCR, profile management, and the Career Catalog work right now. To run Gemini 2.5 career recommendations, skill-gap analyses, and Career Copilot chat, add your{" "}
              <code className="px-1 py-0.5 bg-amber-100 rounded text-xs">GEMINI_API_KEY</code> in{" "}
              <code className="px-1 py-0.5 bg-amber-100 rounded text-xs">backend/.env</code> and restart the backend.
            </Alert>
          )}

          {!summary.onboarding_completed && (
            <Alert tone="info" title="Finish your onboarding profile">
              Complete your remaining background details so recommendations reflect your interests and constraints.{" "}
              <Link href="/onboarding" className="font-semibold text-teal-700 underline">Resume onboarding →</Link>
            </Alert>
          )}

          {/* Key Metric Cards */}
          <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-4">
            <Card className="p-4">
              <p className="text-xs text-slate-500 font-medium">Profile Completion</p>
              <p className="text-2xl font-bold text-slate-900 mt-1">{summary.profile_completion}%</p>
              <div className="mt-2 h-1.5 bg-slate-100 rounded-full overflow-hidden">
                <div className="h-full bg-teal-700" style={{ width: `${summary.profile_completion}%` }} />
              </div>
            </Card>

            <Card className="p-4">
              <p className="text-xs text-slate-500 font-medium">Target Career Goal</p>
              <p className="text-base font-semibold text-slate-900 mt-1 truncate">
                {summary.target_career_title || "Not selected yet"}
              </p>
              <Link href="/recommendations" className="text-xs text-teal-700 hover:underline mt-2 inline-block">
                {summary.recommendations_count > 0 ? "View recommendations →" : "Generate recommendations →"}
              </Link>
            </Card>

            <Card className="p-4">
              <p className="text-xs text-slate-500 font-medium">Academic Records &amp; Docs</p>
              <p className="text-2xl font-bold text-slate-900 mt-1">{summary.verified_records_count} Verified</p>
              <p className="text-xs text-slate-600 mt-1">
                {summary.documents_summary.needs_review > 0
                  ? `${summary.documents_summary.needs_review} waiting for review`
                  : `${summary.documents_summary.total} uploaded documents`}
              </p>
            </Card>

            <Card className="p-4">
              <p className="text-xs text-slate-500 font-medium">Active Roadmap Progress</p>
              <p className="text-2xl font-bold text-slate-900 mt-1">
                {summary.active_roadmap_summary ? `${summary.active_roadmap_summary.completion_percentage}%` : "—"}
              </p>
              <p className="text-xs text-slate-600 mt-1">
                {summary.active_roadmap_summary
                  ? `${summary.active_roadmap_summary.completed_milestones}/${summary.active_roadmap_summary.total_milestones} milestones`
                  : "No active roadmap yet"}
              </p>
            </Card>
          </div>

          {/* Quick Actions */}
          <Card className="p-5">
            <h2 className="text-sm font-semibold text-slate-900 mb-3">Quick Actions</h2>
            <div className="grid grid-cols-2 sm:grid-cols-5 gap-2.5">
              {[
                { href: "/documents", label: "Upload Document", icon: FileText },
                { href: "/careers", label: "Explore Careers", icon: Compass },
                { href: "/roadmap", label: "Continue Roadmap", icon: Map },
                { href: "/copilot", label: "Ask Career Copilot", icon: MessageSquare },
                { href: "/profile", label: "Update Profile", icon: UserCheck },
              ].map((qa) => {
                const Icon = qa.icon;
                return (
                  <Link
                    key={qa.href}
                    href={qa.href}
                    className="flex flex-col items-start gap-2 rounded-xl border border-slate-200 p-3.5 hover:border-teal-600 hover:bg-teal-50/40 transition-colors"
                  >
                    <Icon className="h-4 w-4 text-teal-700" />
                    <span className="text-xs font-medium text-slate-800">{qa.label}</span>
                  </Link>
                );
              })}
            </div>
          </Card>

          {/* Main Grid */}
          <div className="grid lg:grid-cols-12 gap-6">
            {/* Upcoming Milestones */}
            <Card className="lg:col-span-7 p-5 space-y-4">
              <div className="flex items-center justify-between">
                <h2 className="text-base font-semibold text-slate-900">Upcoming Roadmap Milestones</h2>
                <Link href="/roadmap" className="text-xs font-medium text-teal-700 hover:underline">
                  Open full roadmap →
                </Link>
              </div>
              {summary.upcoming_milestones.length > 0 ? (
                <div className="space-y-2.5">
                  {summary.upcoming_milestones.map((m) => (
                    <div key={m.id} className="flex items-start justify-between gap-3 rounded-lg border border-slate-200 p-3">
                      <div>
                        <Badge tone="teal" className="mb-1">{m.stage}</Badge>
                        <p className="text-sm font-medium text-slate-900">{m.title}</p>
                        {m.estimated_effort && (
                          <p className="text-xs text-slate-500 mt-0.5">Effort: {m.estimated_effort}</p>
                        )}
                      </div>
                      <Badge tone={m.status === "in_progress" ? "amber" : "neutral"}>
                        {m.status.replace("_", " ")}
                      </Badge>
                    </div>
                  ))}
                </div>
              ) : (
                <div className="rounded-lg border border-dashed border-slate-300 p-6 text-center space-y-2">
                  <Sparkles className="h-6 w-6 text-slate-400 mx-auto" />
                  <p className="text-sm font-medium text-slate-800">No roadmap milestones yet</p>
                  <p className="text-xs text-slate-500">
                    Verify your academic records and generate a personalized roadmap to track milestones here.
                  </p>
                  <Link href="/roadmap" className="inline-block text-xs font-semibold text-teal-700 underline pt-1">
                    Create a Roadmap
                  </Link>
                </div>
              )}
            </Card>

            {/* Skill Progress Chart */}
            <Card className="lg:col-span-5 p-5 space-y-4">
              <div className="flex items-center justify-between">
                <h2 className="text-base font-semibold text-slate-900">Skill Development Progress</h2>
                <Link href="/skills" className="text-xs font-medium text-teal-700 hover:underline">
                  Manage skills →
                </Link>
              </div>
              {summary.skills_summary.total > 0 ? (
                <div className="h-52 w-full">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={skillChartData} margin={{ top: 8, right: 8, left: -24, bottom: 0 }}>
                      <XAxis dataKey="stage" tick={{ fontSize: 11 }} />
                      <YAxis allowDecimals={false} tick={{ fontSize: 11 }} />
                      <Tooltip />
                      <Bar dataKey="count" fill="#0f766e" radius={[6, 6, 0, 0]} />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              ) : (
                <div className="rounded-lg border border-dashed border-slate-300 p-6 text-center space-y-2">
                  <p className="text-sm font-medium text-slate-800">No skills tracked yet</p>
                  <p className="text-xs text-slate-500">
                    Add your current skills or run a Skill-Gap Analysis to start tracking progress.
                  </p>
                  <Link href="/skills" className="inline-block text-xs font-semibold text-teal-700 underline">
                    Go to Skill-Gap &amp; Tracker
                  </Link>
                </div>
              )}
            </Card>
          </div>

          {/* Notifications & Recent Activity */}
          <div className="grid lg:grid-cols-2 gap-6">
            <Card className="p-5 space-y-3">
              <div className="flex items-center gap-2">
                <Bell className="h-4 w-4 text-teal-700" />
                <h2 className="text-base font-semibold text-slate-900">Notifications</h2>
              </div>
              {notifications.length > 0 ? (
                <div className="space-y-2">
                  {notifications.slice(0, 5).map((n) => (
                    <div
                      key={n.id}
                      className={`rounded-lg border p-3 text-xs flex items-start justify-between gap-3 ${
                        n.is_read ? "border-slate-200 bg-white" : "border-teal-200 bg-teal-50/50"
                      }`}
                    >
                      <div>
                        <p className="font-semibold text-slate-900">{n.title}</p>
                        <p className="text-slate-600 mt-0.5">{n.message}</p>
                      </div>
                      {!n.is_read && (
                        <button onClick={() => markRead(n.id)} className="text-teal-700 font-medium shrink-0 cursor-pointer">
                          Mark read
                        </button>
                      )}
                    </div>
                  ))}
                </div>
              ) : (
                <p className="text-xs text-slate-500">No notifications right now.</p>
              )}
            </Card>

            <Card className="p-5 space-y-3">
              <h2 className="text-base font-semibold text-slate-900">Recent Activity</h2>
              {summary.recent_activities.length > 0 ? (
                <ul className="space-y-2.5 text-xs">
                  {summary.recent_activities.map((act, idx) => (
                    <li key={idx} className="flex items-center justify-between border-b border-slate-100 pb-2 last:border-0">
                      <span className="flex items-center gap-2 text-slate-800">
                        <CheckCircle2 className="h-3.5 w-3.5 text-teal-700" />
                        {act.title}
                      </span>
                      <span className="text-slate-400">{new Date(act.timestamp).toLocaleDateString()}</span>
                    </li>
                  ))}
                </ul>
              ) : (
                <p className="text-xs text-slate-500">
                  Your uploaded documents and verified academic records will appear here.
                </p>
              )}
            </Card>
          </div>
        </div>
      ) : null}
    </AppShell>
  );
}
