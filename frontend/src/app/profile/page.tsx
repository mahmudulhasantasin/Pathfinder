"use client";

import React, { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { Download, Plus, Shield, Trash2 } from "lucide-react";
import { AppShell } from "@/components/AppShell";
import {
  Alert,
  Badge,
  Button,
  Card,
  Input,
  Select,
  Skeleton,
  Textarea,
} from "@/components/ui/primitives";
import { API_BASE, apiFetch, ApiError, clearStoredToken, getStoredToken } from "@/lib/api";
import type { StudentProfile, VerifiedAcademicRecord } from "@/lib/types";

export default function ProfilePage() {
  const router = useRouter();
  const [profile, setProfile] = useState<StudentProfile | null>(null);
  const [records, setRecords] = useState<VerifiedAcademicRecord[]>([]);
  const [aiConsent, setAiConsent] = useState(true);
  const [includeDocsExport, setIncludeDocsExport] = useState(false);
  const [loading, setLoading] = useState(true);
  const [msg, setMsg] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  // Manual qualification form
  const [showAddRec, setShowAddRec] = useState(false);
  const [newRec, setNewRec] = useState({
    document_type: "hsc_certificate",
    education_level: "HSC",
    institution: "",
    board: "",
    group_or_subject: "",
    examination_name: "",
    passing_year: "",
    gpa_or_cgpa: "",
    gpa_scale: "5.00",
  });

  const loadAll = async () => {
    try {
      const [p, r, consents] = await Promise.all([
        apiFetch<StudentProfile>("/profile"),
        apiFetch<VerifiedAcademicRecord[]>("/profile/records"),
        apiFetch<Array<{ consent_type: string; accepted: boolean }>>("/auth/consents"),
      ]);
      setProfile(p);
      setRecords(r);
      const latestAi = consents.find((c) => c.consent_type === "ai_processing");
      if (latestAi) setAiConsent(latestAi.accepted);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadAll();
  }, []);

  const saveProfile = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!profile) return;
    setError(null);
    setMsg(null);
    try {
      const updated = await apiFetch<StudentProfile>("/profile", {
        method: "PUT",
        body: JSON.stringify({
          full_name: profile.full_name,
          current_education_level: profile.current_education_level,
          board_or_institution: profile.board_or_institution,
          academic_group_or_subject: profile.academic_group_or_subject,
          country: profile.country,
          preferred_language: profile.preferred_language,
          interests: profile.interests,
          favorite_subjects: profile.favorite_subjects,
          career_goals: profile.career_goals,
          preferred_location: profile.preferred_location,
          budget_constraint: profile.budget_constraint,
          weekly_study_hours: profile.weekly_study_hours,
        }),
      });
      setProfile(updated);
      setMsg("Academic profile saved.");
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Save failed.");
    }
  };

  const addManualRecord = async (e: React.FormEvent) => {
    e.preventDefault();
    await apiFetch("/profile/records", {
      method: "POST",
      body: JSON.stringify({
        data_source: "student_entered",
        ...newRec,
        passing_year: newRec.passing_year ? Number(newRec.passing_year) : null,
      }),
    });
    setShowAddRec(false);
    setNewRec({
      document_type: "hsc_certificate",
      education_level: "HSC",
      institution: "",
      board: "",
      group_or_subject: "",
      examination_name: "",
      passing_year: "",
      gpa_or_cgpa: "",
      gpa_scale: "5.00",
    });
    setMsg("Manual academic qualification added.");
    await loadAll();
  };

  const deleteRecord = async (id: string) => {
    await apiFetch(`/profile/records/${id}`, { method: "DELETE" });
    setRecords((prev) => prev.filter((r) => r.id !== id));
  };

  const toggleAiConsent = async (accepted: boolean) => {
    setAiConsent(accepted);
    await apiFetch("/auth/consents", {
      method: "POST",
      body: JSON.stringify({ consent_type: "ai_processing", accepted }),
    });
    setMsg(accepted ? "AI processing consent enabled." : "AI processing consent disabled.");
  };

  const handleExportReport = async (format: "html" | "json") => {
    const token = getStoredToken();
    const res = await fetch(
      `${API_BASE}/reports/export?format=${format}&include_documents=${includeDocsExport}`,
      { headers: token ? { Authorization: `Bearer ${token}` } : {} }
    );
    const blob = await res.blob();
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `pathfinder-career-report.${format}`;
    a.click();
    URL.revokeObjectURL(url);
  };

  const handleDeleteAccount = async () => {
    if (!window.confirm("Permanently delete your account, uploaded documents, and all career data? This cannot be undone.")) {
      return;
    }
    await apiFetch("/auth/account", { method: "DELETE" });
    clearStoredToken();
    router.push("/");
  };

  return (
    <AppShell
      title="Academic Profile & Privacy Controls"
      subtitle="Clearly distinguishes student-confirmed records, manual entries, and privacy preferences."
      actions={
        <div className="flex items-center gap-2">
          <Button variant="outline" size="sm" onClick={() => handleExportReport("html")}>
            <Download className="h-3.5 w-3.5" /> Export Report (HTML)
          </Button>
          <Button variant="outline" size="sm" onClick={() => handleExportReport("json")}>
            Export JSON
          </Button>
        </div>
      }
    >
      {loading || !profile ? (
        <Skeleton className="h-72 w-full" />
      ) : (
        <div className="space-y-6">
          {msg && <Alert tone="success">{msg}</Alert>}
          {error && <Alert tone="error">{error}</Alert>}

          {/* Personal & Academic Info */}
          <Card className="p-6">
            <h2 className="text-base font-semibold text-slate-900 mb-4">Personal &amp; Career Preferences</h2>
            <form onSubmit={saveProfile} className="grid sm:grid-cols-2 gap-4">
              <div>
                <label className="block text-xs font-medium text-slate-700 mb-1">Full Name</label>
                <Input
                  value={profile.full_name || ""}
                  onChange={(e) => setProfile({ ...profile, full_name: e.target.value })}
                />
              </div>
              <div>
                <label className="block text-xs font-medium text-slate-700 mb-1">Current Education Level</label>
                <Input
                  value={profile.current_education_level || ""}
                  onChange={(e) => setProfile({ ...profile, current_education_level: e.target.value })}
                />
              </div>
              <div>
                <label className="block text-xs font-medium text-slate-700 mb-1">Board / Institution</label>
                <Input
                  value={profile.board_or_institution || ""}
                  onChange={(e) => setProfile({ ...profile, board_or_institution: e.target.value })}
                />
              </div>
              <div>
                <label className="block text-xs font-medium text-slate-700 mb-1">Group / Major</label>
                <Input
                  value={profile.academic_group_or_subject || ""}
                  onChange={(e) => setProfile({ ...profile, academic_group_or_subject: e.target.value })}
                />
              </div>
              <div>
                <label className="block text-xs font-medium text-slate-700 mb-1">Interests (comma-separated)</label>
                <Input
                  value={profile.interests.join(", ")}
                  onChange={(e) =>
                    setProfile({ ...profile, interests: e.target.value.split(",").map((s) => s.trim()).filter(Boolean) })
                  }
                />
              </div>
              <div>
                <label className="block text-xs font-medium text-slate-700 mb-1">Favorite Subjects (comma-separated)</label>
                <Input
                  value={profile.favorite_subjects.join(", ")}
                  onChange={(e) =>
                    setProfile({
                      ...profile,
                      favorite_subjects: e.target.value.split(",").map((s) => s.trim()).filter(Boolean),
                    })
                  }
                />
              </div>
              <div className="sm:col-span-2">
                <label className="block text-xs font-medium text-slate-700 mb-1">Career Goals</label>
                <Textarea
                  rows={2}
                  value={profile.career_goals || ""}
                  onChange={(e) => setProfile({ ...profile, career_goals: e.target.value })}
                />
              </div>
              <div className="sm:col-span-2 flex justify-end">
                <Button type="submit">Save Profile Changes</Button>
              </div>
            </form>
          </Card>

          {/* Verified Academic History */}
          <Card className="p-6 space-y-4">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div>
                <h2 className="text-base font-semibold text-slate-900">Verified Academic History</h2>
                <p className="text-xs text-slate-500">Only verified or student-entered records are used for AI career analysis.</p>
              </div>
              <Button size="sm" variant="outline" onClick={() => setShowAddRec(!showAddRec)}>
                <Plus className="h-3.5 w-3.5" /> Add Qualification Manually
              </Button>
            </div>

            {showAddRec && (
              <form onSubmit={addManualRecord} className="rounded-xl border border-slate-200 bg-slate-50 p-4 grid sm:grid-cols-3 gap-3">
                <Select
                  value={newRec.document_type}
                  onChange={(e) => setNewRec({ ...newRec, document_type: e.target.value })}
                >
                  <option value="ssc_certificate">SSC / Dakhil</option>
                  <option value="hsc_certificate">HSC / Alim</option>
                  <option value="diploma">Diploma</option>
                  <option value="university_transcript">University Degree</option>
                  <option value="training_certificate">Training Certificate</option>
                </Select>
                <Input
                  placeholder="Education Level (e.g., HSC)"
                  value={newRec.education_level}
                  onChange={(e) => setNewRec({ ...newRec, education_level: e.target.value })}
                />
                <Input
                  placeholder="Institution / College"
                  value={newRec.institution}
                  onChange={(e) => setNewRec({ ...newRec, institution: e.target.value })}
                />
                <Input
                  placeholder="Board (e.g., Dhaka)"
                  value={newRec.board}
                  onChange={(e) => setNewRec({ ...newRec, board: e.target.value })}
                />
                <Input
                  placeholder="GPA / CGPA (e.g., 5.00)"
                  value={newRec.gpa_or_cgpa}
                  onChange={(e) => setNewRec({ ...newRec, gpa_or_cgpa: e.target.value })}
                />
                <Input
                  type="number"
                  placeholder="Passing Year (e.g., 2024)"
                  value={newRec.passing_year}
                  onChange={(e) => setNewRec({ ...newRec, passing_year: e.target.value })}
                />
                <div className="sm:col-span-3 flex justify-end gap-2">
                  <Button type="button" variant="ghost" size="sm" onClick={() => setShowAddRec(false)}>Cancel</Button>
                  <Button type="submit" size="sm">Save Qualification</Button>
                </div>
              </form>
            )}

            {records.length === 0 ? (
              <p className="text-xs text-slate-500">No verified academic records yet. Upload a document or add manually.</p>
            ) : (
              <div className="space-y-2.5">
                {records.map((r) => (
                  <div key={r.id} className="rounded-xl border border-slate-200 p-4 flex items-start justify-between gap-4">
                    <div className="space-y-1">
                      <div className="flex flex-wrap items-center gap-2">
                        <span className="text-sm font-semibold text-slate-900">
                          {r.examination_name || r.degree_title || r.certificate_name || r.education_level || r.document_type}
                        </span>
                        <Badge tone={r.data_source === "student_confirmed" ? "emerald" : "teal"}>
                          {r.data_source === "student_confirmed" ? "OCR + Student Confirmed" : "Student Entered"}
                        </Badge>
                      </div>
                      <p className="text-xs text-slate-600">
                        {[r.institution, r.board, r.group_or_subject, r.passing_year].filter(Boolean).join(" · ")}
                      </p>
                      {r.gpa_or_cgpa && (
                        <p className="text-xs font-medium text-slate-800">
                          Result: {r.gpa_or_cgpa} {r.gpa_scale ? `/ ${r.gpa_scale}` : ""}
                        </p>
                      )}
                    </div>
                    <button onClick={() => deleteRecord(r.id)} className="text-rose-600 hover:text-rose-700 p-1 cursor-pointer">
                      <Trash2 className="h-4 w-4" />
                    </button>
                  </div>
                ))}
              </div>
            )}
          </Card>

          {/* Privacy, Consent & Danger Zone */}
          <Card className="p-6 space-y-4">
            <div className="flex items-center gap-2">
              <Shield className="h-4 w-4 text-teal-700" />
              <h2 className="text-base font-semibold text-slate-900">Privacy, Export &amp; Account Control</h2>
            </div>

            <div className="space-y-3 text-sm">
              <label className="flex items-center justify-between gap-4 rounded-lg border border-slate-200 p-3 cursor-pointer">
                <div>
                  <p className="font-medium text-slate-900">Gemini AI Analysis Consent</p>
                  <p className="text-xs text-slate-500">Allow sending your verified profile summary to Gemini 2.5 for recommendations, skill gaps, roadmaps, and chat.</p>
                </div>
                <input
                  type="checkbox"
                  checked={aiConsent}
                  onChange={(e) => toggleAiConsent(e.target.checked)}
                  className="h-4 w-4"
                />
              </label>

              <label className="flex items-center justify-between gap-4 rounded-lg border border-slate-200 p-3 cursor-pointer">
                <div>
                  <p className="font-medium text-slate-900">Include uploaded document list in exported report</p>
                  <p className="text-xs text-slate-500">Disabled by default for privacy.</p>
                </div>
                <input
                  type="checkbox"
                  checked={includeDocsExport}
                  onChange={(e) => setIncludeDocsExport(e.target.checked)}
                  className="h-4 w-4"
                />
              </label>
            </div>

            <div className="pt-3 border-t border-slate-200 flex items-center justify-between">
              <div>
                <p className="text-sm font-semibold text-rose-700">Delete Account &amp; All Data</p>
                <p className="text-xs text-slate-500">Permanently removes your profile, uploaded files, and history.</p>
              </div>
              <Button variant="danger" size="sm" onClick={handleDeleteAccount}>
                Delete Account
              </Button>
            </div>
          </Card>
        </div>
      )}
    </AppShell>
  );
}
