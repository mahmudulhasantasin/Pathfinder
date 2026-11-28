import Link from "next/link";
import { GraduationCap } from "lucide-react";

export default function PrivacyPolicyPage() {
  return (
    <div className="min-h-screen bg-slate-50 py-12 px-4 sm:px-6">
      <div className="max-w-3xl mx-auto bg-white border border-slate-200 rounded-2xl p-6 sm:p-10 space-y-5">
        <Link href="/" className="inline-flex items-center gap-2 text-sm font-medium text-teal-700">
          <GraduationCap className="h-4 w-4" /> Back to PathFinder BD
        </Link>
        <h1 className="text-2xl font-bold text-slate-900">Privacy Policy</h1>
        <p className="text-sm text-slate-600 leading-relaxed">
          PathFinder BD is designed around privacy-first handling of student academic records and uploaded documents.
        </p>
        <div className="space-y-4 text-sm text-slate-700 leading-relaxed">
          <section>
            <h2 className="font-semibold text-slate-900">1. Data We Collect</h2>
            <p>Account credentials (hashed password), student profile preferences, uploaded academic documents, OCR-extracted drafts, verified academic records, skill progress, roadmaps, and Career Copilot messages.</p>
          </section>
          <section>
            <h2 className="font-semibold text-slate-900">2. Private Document Storage</h2>
            <p>Uploaded PDF and image files are stored in a private non-public directory and accessed only by the authenticated owner through authorized API endpoints.</p>
          </section>
          <section>
            <h2 className="font-semibold text-slate-900">3. AI Processing &amp; Consent</h2>
            <p>When AI processing consent is enabled and Gemini API is configured, verified profile summaries (or consented document OCR requests) are sent to Google Gemini solely to generate your career guidance. You may withdraw AI consent, delete individual documents, or delete your entire account at any time from Profile &amp; Privacy Settings.</p>
          </section>
        </div>
      </div>
    </div>
  );
}
