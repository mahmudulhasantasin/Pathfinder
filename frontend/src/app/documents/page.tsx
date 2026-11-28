"use client";

import React, { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import {
  AlertTriangle,
  Camera,
  CheckCircle2,
  FileText,
  RefreshCw,
  Trash2,
  UploadCloud,
} from "lucide-react";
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
import { apiFetch, ApiError, fetchAuthorizedBlobUrl } from "@/lib/api";
import type { SubjectGrade, UploadedDocument } from "@/lib/types";
import { formatBytes } from "@/lib/utils";

function confidenceTone(c: number): "emerald" | "amber" | "rose" {
  if (c >= 0.8) return "emerald";
  if (c >= 0.5) return "amber";
  return "rose";
}

export default function DocumentsPage() {
  const [docs, setDocs] = useState<UploadedDocument[]>([]);
  const [loading, setLoading] = useState(true);
  const [uploading, setUploading] = useState(false);
  const [categoryHint, setCategoryHint] = useState("hsc_certificate");
  const [error, setError] = useState<string | null>(null);
  const [notice, setNotice] = useState<string | null>(null);
  const [dragOver, setDragOver] = useState(false);

  // Selected document for side-by-side Review & Verification
  const [selectedDoc, setSelectedDoc] = useState<UploadedDocument | null>(null);
  const [previewUrl, setPreviewUrl] = useState<string | null>(null);
  const [savingVerify, setSavingVerify] = useState(false);

  // Editable review form state
  const [formState, setFormState] = useState({
    document_type: "academic_record",
    student_name: "",
    institution: "",
    education_level: "",
    board: "",
    group_or_subject: "",
    examination_name: "",
    passing_year: "",
    gpa_or_cgpa: "",
    gpa_scale: "",
    total_marks: "",
    degree_title: "",
    major_or_specialization: "",
    certificate_name: "",
    issuing_organization: "",
    completion_date: "",
    notes: "",
  });
  const [subjectGrades, setSubjectGrades] = useState<SubjectGrade[]>([]);

  const loadDocuments = useCallback(async () => {
    try {
      const list = await apiFetch<UploadedDocument[]>("/documents");
      setDocs(list);
      setSelectedDoc((prev) => {
        if (!prev) return list[0] || null;
        return list.find((d) => d.id === prev.id) || list[0] || null;
      });
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadDocuments();
  }, [loadDocuments]);

  // Poll while any document is queued or processing
  useEffect(() => {
    const hasPending = docs.some((d) => d.status === "queued" || d.status === "processing");
    if (!hasPending) return;
    const timer = setInterval(() => {
      loadDocuments();
    }, 2000);
    return () => clearInterval(timer);
  }, [docs, loadDocuments]);

  // Populate form & authorized preview when selectedDoc changes
  useEffect(() => {
    let active = true;
    let objUrl: string | null = null;
    if (!selectedDoc) {
      setPreviewUrl(null);
      return;
    }

    fetchAuthorizedBlobUrl(`/documents/${selectedDoc.id}/file`)
      .then((url) => {
        if (active) {
          objUrl = url;
          setPreviewUrl(url);
        }
      })
      .catch(() => setPreviewUrl(null));

    const ex = selectedDoc.extracted_record;
    const f = ex?.extracted_fields || {};
    const val = (k: string) => (f[k]?.value !== undefined && f[k]?.value !== null ? String(f[k].value) : "");

    setFormState({
      document_type: ex?.document_type || selectedDoc.document_category_hint || "academic_record",
      student_name: val("student_name"),
      institution: val("institution"),
      education_level: val("education_level"),
      board: val("board"),
      group_or_subject: val("group_or_subject"),
      examination_name: val("examination_name"),
      passing_year: val("passing_year"),
      gpa_or_cgpa: val("gpa_or_cgpa"),
      gpa_scale: val("gpa_scale"),
      total_marks: val("total_marks"),
      degree_title: val("degree_title"),
      major_or_specialization: val("major_or_specialization"),
      certificate_name: val("certificate_name"),
      issuing_organization: val("issuing_organization"),
      completion_date: val("completion_date"),
      notes: "",
    });
    setSubjectGrades(ex?.subject_grades || []);

    return () => {
      active = false;
      if (objUrl) URL.revokeObjectURL(objUrl);
    };
  }, [selectedDoc?.id, selectedDoc?.updated_at]);

  const handleFiles = async (files: FileList | null) => {
    if (!files || files.length === 0) return;
    setError(null);
    setNotice(null);
    setUploading(true);

    try {
      for (const file of Array.from(files)) {
        const form = new FormData();
        form.append("file", file);
        form.append("category_hint", categoryHint);
        await apiFetch<UploadedDocument>("/documents/upload", { method: "POST", body: form }, true);
      }
      setNotice("Document(s) uploaded privately and queued for OCR analysis.");
      await loadDocuments();
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Upload failed.");
    } finally {
      setUploading(false);
    }
  };

  const handleRetry = async (docId: string) => {
    setError(null);
    await apiFetch(`/ocr/documents/${docId}/retry`, { method: "POST" });
    setNotice("OCR processing restarted.");
    await loadDocuments();
  };

  const handleDelete = async (docId: string) => {
    await apiFetch(`/documents/${docId}`, { method: "DELETE" });
    setNotice("Document removed from private storage.");
    await loadDocuments();
  };

  const handleVerifySave = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedDoc) return;
    setSavingVerify(true);
    setError(null);
    setNotice(null);
    try {
      await apiFetch(`/ocr/documents/${selectedDoc.id}/verify`, {
        method: "POST",
        body: JSON.stringify({
          document_type: formState.document_type,
          student_name: formState.student_name || null,
          institution: formState.institution || null,
          education_level: formState.education_level || null,
          board: formState.board || null,
          group_or_subject: formState.group_or_subject || null,
          examination_name: formState.examination_name || null,
          passing_year: formState.passing_year ? Number(formState.passing_year) : null,
          gpa_or_cgpa: formState.gpa_or_cgpa || null,
          gpa_scale: formState.gpa_scale || null,
          total_marks: formState.total_marks || null,
          degree_title: formState.degree_title || null,
          major_or_specialization: formState.major_or_specialization || null,
          certificate_name: formState.certificate_name || null,
          issuing_organization: formState.issuing_organization || null,
          completion_date: formState.completion_date || null,
          notes: formState.notes || null,
          subject_grades: subjectGrades.filter((s) => s.subject.trim()),
        }),
      });
      setNotice("Academic record confirmed and saved to your Verified Profile!");
      await loadDocuments();
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Could not save verified record.");
    } finally {
      setSavingVerify(false);
    }
  };

  return (
    <AppShell
      title="Academic Documents & OCR Verification"
      subtitle="Upload certificates or transcripts privately, review OCR extractions side-by-side, and confirm verified records."
      actions={
        <Link
          href="/recommendations"
          className="inline-flex items-center gap-2 rounded-lg border border-slate-300 bg-white px-4 py-2 text-sm font-medium text-slate-800 hover:bg-slate-50"
        >
          Proceed to Career Analysis →
        </Link>
      }
    >
      <div className="space-y-6">
        {error && <Alert tone="error">{error}</Alert>}
        {notice && <Alert tone="success">{notice}</Alert>}

        {/* Upload Zone */}
        <Card className="p-5 space-y-4">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
            <div>
              <h2 className="text-base font-semibold text-slate-900">Upload Academic Document</h2>
              <p className="text-xs text-slate-500">
                Supports PDF, JPG, JPEG, PNG (up to 10 MB, 15 PDF pages). Stored privately; never public.
              </p>
            </div>
            <div className="w-full sm:w-56">
              <Select value={categoryHint} onChange={(e) => setCategoryHint(e.target.value)}>
                <option value="ssc_certificate">SSC / Dakhil Certificate</option>
                <option value="hsc_certificate">HSC / Alim Certificate</option>
                <option value="diploma">Polytechnic Diploma</option>
                <option value="university_transcript">University Transcript</option>
                <option value="training_certificate">Training / Course Certificate</option>
              </Select>
            </div>
          </div>

          <div
            onDragOver={(e) => {
              e.preventDefault();
              setDragOver(true);
            }}
            onDragLeave={() => setDragOver(false)}
            onDrop={(e) => {
              e.preventDefault();
              setDragOver(false);
              handleFiles(e.dataTransfer.files);
            }}
            className={`rounded-xl border-2 border-dashed p-6 text-center transition-colors ${
              dragOver ? "border-teal-600 bg-teal-50" : "border-slate-300 bg-slate-50/70"
            }`}
          >
            <UploadCloud className="h-8 w-8 text-teal-700 mx-auto mb-2" />
            <p className="text-sm font-medium text-slate-800">
              Drag and drop documents here, or choose files from your device
            </p>
            <div className="flex flex-wrap items-center justify-center gap-3 mt-4">
              <label className="cursor-pointer inline-flex items-center gap-2 rounded-lg bg-teal-700 px-4 py-2 text-xs font-medium text-white hover:bg-teal-800">
                <UploadCloud className="h-3.5 w-3.5" />
                {uploading ? "Uploading..." : "Select PDF / Image"}
                <input
                  type="file"
                  multiple
                  accept=".pdf,.jpg,.jpeg,.png,application/pdf,image/jpeg,image/png"
                  className="hidden"
                  onChange={(e) => handleFiles(e.target.files)}
                  disabled={uploading}
                />
              </label>
              <label className="cursor-pointer inline-flex items-center gap-2 rounded-lg border border-slate-300 bg-white px-4 py-2 text-xs font-medium text-slate-800 hover:bg-slate-50">
                <Camera className="h-3.5 w-3.5" />
                Use Camera
                <input
                  type="file"
                  accept="image/*"
                  capture="environment"
                  className="hidden"
                  onChange={(e) => handleFiles(e.target.files)}
                  disabled={uploading}
                />
              </label>
            </div>
          </div>
        </Card>

        {/* Uploaded List + Side-by-Side Review */}
        {loading ? (
          <Skeleton className="h-64 w-full" />
        ) : docs.length === 0 ? (
          <Card className="p-8 text-center space-y-2">
            <FileText className="h-8 w-8 text-slate-400 mx-auto" />
            <p className="text-sm font-semibold text-slate-900">No documents uploaded yet</p>
            <p className="text-xs text-slate-500 max-w-md mx-auto">
              Upload your SSC/HSC certificate or university transcript above, or{" "}
              <Link href="/profile" className="text-teal-700 underline">add qualifications manually</Link>.
            </p>
          </Card>
        ) : (
          <div className="grid lg:grid-cols-12 gap-6 items-start">
            {/* Document List */}
            <div className="lg:col-span-4 space-y-2.5">
              <h3 className="text-xs font-semibold uppercase tracking-wider text-slate-500 px-1">
                Uploaded Documents ({docs.length})
              </h3>
              {docs.map((doc) => {
                const active = selectedDoc?.id === doc.id;
                const badgeTone =
                  doc.status === "verified"
                    ? "emerald"
                    : doc.status === "failed"
                    ? "rose"
                    : doc.status === "needs_review"
                    ? "amber"
                    : "neutral";
                return (
                  <div
                    key={doc.id}
                    onClick={() => setSelectedDoc(doc)}
                    className={`rounded-xl border p-3.5 cursor-pointer transition-colors ${
                      active ? "border-teal-600 bg-teal-50/40" : "border-slate-200 bg-white hover:bg-slate-50"
                    }`}
                  >
                    <div className="flex items-start justify-between gap-2">
                      <p className="text-sm font-medium text-slate-900 truncate">{doc.original_filename}</p>
                      <Badge tone={badgeTone}>{doc.status.replace("_", " ")}</Badge>
                    </div>
                    <p className="text-xs text-slate-500 mt-1">
                      {formatBytes(doc.file_size_bytes)} · {doc.page_count} page(s)
                    </p>
                    <div className="flex items-center gap-3 mt-2.5">
                      <button
                        type="button"
                        onClick={(e) => {
                          e.stopPropagation();
                          handleRetry(doc.id);
                        }}
                        className="text-xs text-teal-700 hover:underline inline-flex items-center gap-1 cursor-pointer"
                      >
                        <RefreshCw className="h-3 w-3" /> Retry OCR
                      </button>
                      <button
                        type="button"
                        onClick={(e) => {
                          e.stopPropagation();
                          handleDelete(doc.id);
                        }}
                        className="text-xs text-rose-600 hover:underline inline-flex items-center gap-1 cursor-pointer"
                      >
                        <Trash2 className="h-3 w-3" /> Delete
                      </button>
                    </div>
                  </div>
                );
              })}
            </div>

            {/* Review & Verification Panel */}
            {selectedDoc && (
              <Card className="lg:col-span-8 p-5 space-y-5">
                <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-200 pb-3">
                  <div>
                    <h3 className="text-base font-semibold text-slate-900">
                      Review &amp; Verify: {selectedDoc.original_filename}
                    </h3>
                    <p className="text-xs text-slate-500">
                      OCR Provider: {selectedDoc.latest_ocr_job?.provider || "local_hybrid"} · Overall Confidence:{" "}
                      {selectedDoc.extracted_record
                        ? `${Math.round(selectedDoc.extracted_record.overall_confidence * 100)}%`
                        : "Pending"}
                    </p>
                  </div>
                  {selectedDoc.status === "verified" && (
                    <Badge tone="emerald">
                      <CheckCircle2 className="h-3.5 w-3.5" /> Confirmed in Profile
                    </Badge>
                  )}
                </div>

                {(selectedDoc.error_message || selectedDoc.extracted_record?.review_reason) && (
                  <Alert
                    tone={selectedDoc.status === "failed" || (selectedDoc.extracted_record?.overall_confidence ?? 1) < 0.5 ? "warning" : "info"}
                  >
                    <div className="flex items-start gap-2">
                      <AlertTriangle className="h-4 w-4 shrink-0 mt-0.5" />
                      <span>{selectedDoc.error_message || selectedDoc.extracted_record?.review_reason}</span>
                    </div>
                  </Alert>
                )}

                <div className="grid md:grid-cols-2 gap-5">
                  {/* Document Preview */}
                  <div className="space-y-2">
                    <p className="text-xs font-semibold text-slate-700">Original Document Preview</p>
                    <div className="rounded-xl border border-slate-200 bg-slate-100 h-80 overflow-hidden flex items-center justify-center">
                      {previewUrl ? (
                        selectedDoc.mime_type === "application/pdf" ? (
                          <iframe src={previewUrl} title="Document preview" className="w-full h-full" />
                        ) : (
                          <img src={previewUrl} alt={selectedDoc.original_filename} className="max-h-full max-w-full object-contain" />
                        )
                      ) : (
                        <span className="text-xs text-slate-500">Loading private preview...</span>
                      )}
                    </div>
                  </div>

                  {/* Editable Verification Form */}
                  <form onSubmit={handleVerifySave} className="space-y-3">
                    <div className="flex items-center justify-between">
                      <p className="text-xs font-semibold text-slate-700">Extracted &amp; Editable Fields</p>
                      {selectedDoc.extracted_record && (
                        <Badge tone={confidenceTone(selectedDoc.extracted_record.overall_confidence)}>
                          {Math.round(selectedDoc.extracted_record.overall_confidence * 100)}% OCR Confidence
                        </Badge>
                      )}
                    </div>

                    <div className="grid grid-cols-2 gap-2.5">
                      <div>
                        <label className="block text-[11px] font-medium text-slate-600 mb-0.5">Document Type</label>
                        <Select
                          value={formState.document_type}
                          onChange={(e) => setFormState({ ...formState, document_type: e.target.value })}
                        >
                          <option value="ssc_certificate">SSC Certificate</option>
                          <option value="hsc_certificate">HSC Certificate</option>
                          <option value="diploma">Diploma</option>
                          <option value="university_transcript">University Transcript</option>
                          <option value="training_certificate">Training Certificate</option>
                          <option value="academic_record">Other Academic Record</option>
                        </Select>
                      </div>
                      <div>
                        <label className="block text-[11px] font-medium text-slate-600 mb-0.5">Education Level</label>
                        <Input
                          placeholder="SSC / HSC / Undergraduate"
                          value={formState.education_level}
                          onChange={(e) => setFormState({ ...formState, education_level: e.target.value })}
                        />
                      </div>
                    </div>

                    <div className="grid grid-cols-2 gap-2.5">
                      <div>
                        <label className="block text-[11px] font-medium text-slate-600 mb-0.5">Institution</label>
                        <Input
                          placeholder="College / University"
                          value={formState.institution}
                          onChange={(e) => setFormState({ ...formState, institution: e.target.value })}
                        />
                      </div>
                      <div>
                        <label className="block text-[11px] font-medium text-slate-600 mb-0.5">Board / Authority</label>
                        <Input
                          placeholder="e.g., Dhaka Board"
                          value={formState.board}
                          onChange={(e) => setFormState({ ...formState, board: e.target.value })}
                        />
                      </div>
                    </div>

                    <div className="grid grid-cols-3 gap-2.5">
                      <div>
                        <label className="block text-[11px] font-medium text-slate-600 mb-0.5">GPA / CGPA</label>
                        <Input
                          placeholder="5.00"
                          value={formState.gpa_or_cgpa}
                          onChange={(e) => setFormState({ ...formState, gpa_or_cgpa: e.target.value })}
                        />
                      </div>
                      <div>
                        <label className="block text-[11px] font-medium text-slate-600 mb-0.5">Scale</label>
                        <Input
                          placeholder="5.00 or 4.00"
                          value={formState.gpa_scale}
                          onChange={(e) => setFormState({ ...formState, gpa_scale: e.target.value })}
                        />
                      </div>
                      <div>
                        <label className="block text-[11px] font-medium text-slate-600 mb-0.5">Passing Year</label>
                        <Input
                          type="number"
                          placeholder="2024"
                          value={formState.passing_year}
                          onChange={(e) => setFormState({ ...formState, passing_year: e.target.value })}
                        />
                      </div>
                    </div>

                    <div className="grid grid-cols-2 gap-2.5">
                      <div>
                        <label className="block text-[11px] font-medium text-slate-600 mb-0.5">Group / Major</label>
                        <Input
                          placeholder="Science / CSE"
                          value={formState.group_or_subject || formState.major_or_specialization}
                          onChange={(e) =>
                            setFormState({
                              ...formState,
                              group_or_subject: e.target.value,
                              major_or_specialization: e.target.value,
                            })
                          }
                        />
                      </div>
                      <div>
                        <label className="block text-[11px] font-medium text-slate-600 mb-0.5">Exam / Degree / Cert Title</label>
                        <Input
                          placeholder="HSC / B.Sc. in CSE"
                          value={formState.examination_name || formState.degree_title || formState.certificate_name}
                          onChange={(e) =>
                            setFormState({
                              ...formState,
                              examination_name: e.target.value,
                              degree_title: e.target.value,
                            })
                          }
                        />
                      </div>
                    </div>

                    <div>
                      <label className="block text-[11px] font-medium text-slate-600 mb-0.5">Notes (Optional)</label>
                      <Textarea
                        rows={2}
                        placeholder="Any corrections or context..."
                        value={formState.notes}
                        onChange={(e) => setFormState({ ...formState, notes: e.target.value })}
                      />
                    </div>

                    <Button type="submit" disabled={savingVerify} className="w-full">
                      <CheckCircle2 className="h-4 w-4" />
                      {savingVerify ? "Saving..." : "Confirm & Save to Verified Profile"}
                    </Button>
                  </form>
                </div>

                {/* Subject Grades Section */}
                <div className="border-t border-slate-200 pt-4 space-y-2.5">
                  <div className="flex items-center justify-between">
                    <p className="text-xs font-semibold text-slate-700">Subject-wise Grades (Editable)</p>
                    <Button
                      type="button"
                      size="sm"
                      variant="outline"
                      onClick={() => setSubjectGrades([...subjectGrades, { subject: "", grade: "", marks: "" }])}
                    >
                      + Add Subject
                    </Button>
                  </div>
                  {subjectGrades.length > 0 ? (
                    <div className="grid sm:grid-cols-2 gap-2">
                      {subjectGrades.map((sg, idx) => (
                        <div key={idx} className="flex items-center gap-2">
                          <Input
                            placeholder="Subject"
                            value={sg.subject}
                            onChange={(e) => {
                              const copy = [...subjectGrades];
                              copy[idx] = { ...copy[idx], subject: e.target.value };
                              setSubjectGrades(copy);
                            }}
                          />
                          <Input
                            className="w-20"
                            placeholder="Grade"
                            value={sg.grade || ""}
                            onChange={(e) => {
                              const copy = [...subjectGrades];
                              copy[idx] = { ...copy[idx], grade: e.target.value };
                              setSubjectGrades(copy);
                            }}
                          />
                          <Input
                            className="w-20"
                            placeholder="Marks"
                            value={sg.marks || ""}
                            onChange={(e) => {
                              const copy = [...subjectGrades];
                              copy[idx] = { ...copy[idx], marks: e.target.value };
                              setSubjectGrades(copy);
                            }}
                          />
                        </div>
                      ))}
                    </div>
                  ) : (
                    <p className="text-xs text-slate-500">No subject-wise grades extracted yet. Click &ldquo;+ Add Subject&rdquo; if needed.</p>
                  )}
                </div>
              </Card>
            )}
          </div>
        )}
      </div>
    </AppShell>
  );
}
