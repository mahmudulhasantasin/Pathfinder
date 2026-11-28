import Link from "next/link";
import { GraduationCap } from "lucide-react";

export default function TermsOfServicePage() {
  return (
    <div className="min-h-screen bg-slate-50 py-12 px-4 sm:px-6">
      <div className="max-w-3xl mx-auto bg-white border border-slate-200 rounded-2xl p-6 sm:p-10 space-y-5">
        <Link href="/" className="inline-flex items-center gap-2 text-sm font-medium text-teal-700">
          <GraduationCap className="h-4 w-4" /> Back to PathFinder BD
        </Link>
        <h1 className="text-2xl font-bold text-slate-900">Terms of Service</h1>
        <div className="space-y-4 text-sm text-slate-700 leading-relaxed">
          <section>
            <h2 className="font-semibold text-slate-900">1. Educational Guidance Disclaimer</h2>
            <p>PathFinder BD provides informational career and educational planning tools. We do not guarantee university admission, scholarship awards, visa approvals, or employment outcomes.</p>
          </section>
          <section>
            <h2 className="font-semibold text-slate-900">2. Student Verification Responsibility</h2>
            <p>Automated OCR and AI models can make mistakes. You are responsible for reviewing and confirming extracted academic details before relying on recommendations or roadmaps.</p>
          </section>
          <section>
            <h2 className="font-semibold text-slate-900">3. Appropriate Use</h2>
            <p>Upload only documents that belong to you or that you are authorized to process. You retain ownership of your records and may delete your account at any time.</p>
          </section>
        </div>
      </div>
    </div>
  );
}
