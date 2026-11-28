"use client";

import React, { useState } from "react";
import Link from "next/link";
import {
  ArrowRight,
  CheckCircle2,
  ChevronDown,
  Compass,
  FileSearch,
  GraduationCap,
  Lock,
  Map,
  MessageSquare,
  ShieldCheck,
  Sparkles,
  Target,
  TrendingUp,
} from "lucide-react";

const FAQS = [
  {
    q: "How are my academic documents processed and stored?",
    a: "Your uploaded SSC, HSC, Diploma, or university transcripts are stored privately on the server and are never exposed through public URLs. You can inspect, edit, or permanently delete your documents and account at any time.",
  },
  {
    q: "What if OCR misreads a grade or subject name?",
    a: "Every extracted field includes a confidence indicator and enters a review screen before becoming part of your verified academic profile. You always have full control to correct, confirm, or manually add qualifications.",
  },
  {
    q: "Does PathFinder BD guarantee university admission, scholarships, or jobs?",
    a: "No. PathFinder BD provides explainable, evidence-based educational and career guidance to help you make informed decisions. Admission rules, scholarships, and hiring outcomes depend on institutions and employers.",
  },
  {
    q: "Which academic documents are supported?",
    a: "You can upload PDF, JPG, JPEG, and PNG files including Bangladesh SSC/HSC mark sheets and certificates, Polytechnic Diplomas, university transcripts, training certificates, and professional certifications.",
  },
  {
    q: "How does the AI recommendation engine work?",
    a: "Using Gemini 2.5 on the backend, the platform analyzes only your verified academic profile, confirmed skills, interests, and constraints—and explains why each pathway suits you alongside missing skills and limitations.",
  },
];

export default function LandingPage() {
  const [openFaq, setOpenFaq] = useState<number | null>(0);

  return (
    <div className="min-h-screen bg-slate-50 text-slate-900">
      {/* Navbar */}
      <header className="sticky top-0 z-30 bg-white/90 backdrop-blur border-b border-slate-200">
        <div className="max-w-6xl mx-auto px-4 sm:px-6 h-16 flex items-center justify-between">
          <Link href="/" className="flex items-center gap-2.5">
            <div className="h-8 w-8 rounded-lg bg-teal-700 text-white flex items-center justify-center">
              <GraduationCap className="h-5 w-5" />
            </div>
            <span className="font-semibold tracking-tight text-slate-900">PathFinder BD</span>
          </Link>
          <nav className="hidden md:flex items-center gap-6 text-sm text-slate-600">
            <a href="#how-it-works" className="hover:text-slate-900">How It Works</a>
            <a href="#features" className="hover:text-slate-900">Features</a>
            <a href="#example-roadmap" className="hover:text-slate-900">Example Roadmap</a>
            <a href="#privacy" className="hover:text-slate-900">Privacy</a>
            <a href="#faq" className="hover:text-slate-900">FAQ</a>
          </nav>
          <div className="flex items-center gap-2.5">
            <Link
              href="/auth/login"
              className="px-3.5 py-2 text-sm font-medium text-slate-700 hover:text-slate-900"
            >
              Sign in
            </Link>
            <Link
              href="/auth/register"
              className="px-4 py-2 rounded-lg bg-teal-700 text-white text-sm font-medium hover:bg-teal-800 transition-colors"
            >
              Get Started
            </Link>
          </div>
        </div>
      </header>

      {/* Hero */}
      <section className="pt-14 pb-16 sm:pt-20 sm:pb-24 border-b border-slate-200 bg-white">
        <div className="max-w-6xl mx-auto px-4 sm:px-6 grid lg:grid-cols-12 gap-10 items-center">
          <div className="lg:col-span-6 space-y-6">
            <div className="inline-flex items-center gap-2 rounded-full border border-teal-200 bg-teal-50 px-3 py-1 text-xs font-medium text-teal-800">
              <ShieldCheck className="h-3.5 w-3.5" />
              Built for SSC, HSC, Diploma &amp; University Students
            </div>
            <h1 className="text-3xl sm:text-5xl font-bold tracking-tight text-slate-900 leading-tight">
              Turn your academic records into an honest, structured career plan.
            </h1>
            <p className="text-base sm:text-lg text-slate-600 leading-relaxed">
              Upload your certificates or transcripts, verify extracted grades on your own terms, discover suitable academic and career pathways with explainable AI, and follow a personalized roadmap—without hype or fabricated promises.
            </p>
            <div className="flex flex-wrap items-center gap-3 pt-1">
              <Link
                href="/auth/register"
                className="inline-flex items-center gap-2 rounded-lg bg-teal-700 px-5 py-3 text-sm font-semibold text-white hover:bg-teal-800 transition-colors"
              >
                Start My Career Journey
                <ArrowRight className="h-4 w-4" />
              </Link>
              <a
                href="#how-it-works"
                className="inline-flex items-center gap-2 rounded-lg border border-slate-300 bg-white px-5 py-3 text-sm font-semibold text-slate-800 hover:bg-slate-50 transition-colors"
              >
                Explore How It Works
              </a>
            </div>
            <p className="text-xs text-slate-500">
              Privacy-first local storage · Student-verified OCR · Explainable Gemini 2.5 guidance · No guaranteed-outcome claims
            </p>
          </div>

          {/* Product Preview Card */}
          <div className="lg:col-span-6">
            <div className="rounded-2xl border border-slate-200 bg-slate-50 p-5 shadow-sm space-y-4">
              <div className="flex items-center justify-between border-b border-slate-200 pb-3">
                <div>
                  <p className="text-xs font-medium text-teal-700 uppercase tracking-wider">Product Preview</p>
                  <p className="text-sm font-semibold text-slate-900">Verified Academic &amp; Career Workspace</p>
                </div>
                <span className="text-xs rounded-full bg-emerald-50 text-emerald-800 border border-emerald-200 px-2.5 py-0.5 font-medium">
                  Student Verified
                </span>
              </div>

              <div className="grid sm:grid-cols-2 gap-3">
                <div className="rounded-xl bg-white border border-slate-200 p-3.5">
                  <p className="text-xs text-slate-500">Verified Qualification</p>
                  <p className="text-sm font-semibold text-slate-900 mt-1">HSC (Science) · Dhaka Board</p>
                  <p className="text-xs text-slate-600 mt-0.5">GPA 5.00 / 5.00 · Higher Math, Physics, ICT</p>
                </div>
                <div className="rounded-xl bg-white border border-slate-200 p-3.5">
                  <p className="text-xs text-slate-500">Target Pathway</p>
                  <p className="text-sm font-semibold text-slate-900 mt-1">Software Engineer</p>
                  <p className="text-xs text-slate-600 mt-0.5">B.Sc. CSE or Polytechnic + Portfolio Track</p>
                </div>
              </div>

              <div className="rounded-xl bg-white border border-slate-200 p-4 space-y-2.5">
                <div className="flex items-center justify-between">
                  <span className="text-xs font-semibold text-slate-700">Skill-Gap Snapshot</span>
                  <span className="text-xs text-slate-500">Illustrative Example</span>
                </div>
                <div className="space-y-1.5 text-xs">
                  <div className="flex items-center justify-between">
                    <span className="text-slate-700">Python &amp; Logic Fundamentals</span>
                    <span className="text-emerald-700 font-medium">Practiced</span>
                  </div>
                  <div className="flex items-center justify-between">
                    <span className="text-slate-700">SQL &amp; Relational Modeling</span>
                    <span className="text-amber-700 font-medium">Priority Gap</span>
                  </div>
                  <div className="flex items-center justify-between">
                    <span className="text-slate-700">REST API &amp; Automated Testing</span>
                    <span className="text-slate-500 font-medium">Next Stage</span>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* How It Works */}
      <section id="how-it-works" className="py-16 sm:py-20 max-w-6xl mx-auto px-4 sm:px-6">
        <div className="max-w-2xl mb-10">
          <h2 className="text-2xl sm:text-3xl font-bold text-slate-900">How PathFinder BD works</h2>
          <p className="text-slate-600 mt-2">
            A transparent four-step workflow that keeps you in full control of your academic data and career decisions.
          </p>
        </div>
        <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-5">
          {[
            {
              step: "01",
              title: "Upload academic documents",
              desc: "Securely upload PDF or photo scans of SSC, HSC, Diploma, or university transcripts.",
            },
            {
              step: "02",
              title: "Review your academic profile",
              desc: "Inspect OCR-extracted grades beside your document preview, fix any errors, and confirm.",
            },
            {
              step: "03",
              title: "Discover suitable career paths",
              desc: "See multiple realistic pathways—academic, technical, or vocational—with clear reasoning.",
            },
            {
              step: "04",
              title: "Build & follow your roadmap",
              desc: "Track missing skills, complete practical project milestones, and ask the Career Copilot.",
            },
          ].map((item) => (
            <div key={item.step} className="rounded-xl border border-slate-200 bg-white p-5">
              <span className="text-xs font-bold text-teal-700 tracking-wider">{item.step}</span>
              <h3 className="text-base font-semibold text-slate-900 mt-2">{item.title}</h3>
              <p className="text-sm text-slate-600 mt-1.5 leading-relaxed">{item.desc}</p>
            </div>
          ))}
        </div>
      </section>

      {/* Features */}
      <section id="features" className="py-16 sm:py-20 bg-white border-y border-slate-200">
        <div className="max-w-6xl mx-auto px-4 sm:px-6">
          <div className="max-w-2xl mb-10">
            <h2 className="text-2xl sm:text-3xl font-bold text-slate-900">Everything needed to plan with clarity</h2>
            <p className="text-slate-600 mt-2">
              Designed for Bangladesh educational pathways and adaptable to international study or work goals.
            </p>
          </div>
          <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-6">
            {[
              {
                icon: FileSearch,
                title: "AI-Powered Document Analysis",
                desc: "Extracts exam name, board, GPA/CGPA, and subject grades with confidence indicators and manual verification.",
              },
              {
                icon: Sparkles,
                title: "Explainable Career Recommendations",
                desc: "Shows why a career suits your profile, what qualifications apply, and honest limitations.",
              },
              {
                icon: Target,
                title: "Skill-Gap Analysis",
                desc: "Maps your confirmed skills against target career expectations and prioritizes what to learn next.",
              },
              {
                icon: Map,
                title: "Personalized Career Roadmap",
                desc: "Stage-by-stage milestones adapted to your education level, weekly study hours, and budget.",
              },
              {
                icon: MessageSquare,
                title: "AI Career Copilot",
                desc: "Ask questions grounded in your verified profile—compare paths, plan weekly study, or adjust goals.",
              },
              {
                icon: TrendingUp,
                title: "Progress Tracking & Reports",
                desc: "Track skills from Not Started to Completed and export a clean career guidance report anytime.",
              },
            ].map((feat) => {
              const Icon = feat.icon;
              return (
                <div key={feat.title} className="rounded-xl border border-slate-200 bg-slate-50/50 p-6">
                  <div className="h-9 w-9 rounded-lg bg-teal-50 text-teal-700 border border-teal-200 flex items-center justify-center mb-4">
                    <Icon className="h-5 w-5" />
                  </div>
                  <h3 className="text-base font-semibold text-slate-900">{feat.title}</h3>
                  <p className="text-sm text-slate-600 mt-1.5 leading-relaxed">{feat.desc}</p>
                </div>
              );
            })}
          </div>
        </div>
      </section>

      {/* Illustrative Example Roadmap */}
      <section id="example-roadmap" className="py-16 sm:py-20 max-w-6xl mx-auto px-4 sm:px-6">
        <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-4 mb-8">
          <div>
            <span className="inline-block text-xs font-semibold uppercase tracking-wider text-amber-800 bg-amber-50 border border-amber-200 rounded-full px-3 py-1 mb-2">
              Illustrative Example (Not Real Student Data)
            </span>
            <h2 className="text-2xl sm:text-3xl font-bold text-slate-900">Sample Post-HSC Career Roadmap</h2>
            <p className="text-slate-600 mt-1">
              Example path for an HSC Science graduate exploring Software Engineering in Bangladesh.
            </p>
          </div>
          <Link href="/careers" className="text-sm font-medium text-teal-700 hover:text-teal-800 inline-flex items-center gap-1">
            Browse Career Catalog <ArrowRight className="h-4 w-4" />
          </Link>
        </div>

        <div className="grid md:grid-cols-3 gap-5">
          {[
            {
              stage: "Stage 1 · Foundation",
              title: "Programming & Logic Basics",
              items: ["Learn Python fundamentals & Git", "Solve 25 structured logic problems", "Verify B.Sc. CSE / SWE admission criteria"],
            },
            {
              stage: "Stage 2 · Practical Projects",
              title: "Full-Stack & Database Skills",
              items: ["Build a relational SQL + REST API app", "Write automated unit tests", "Document architecture clearly on GitHub"],
            },
            {
              stage: "Stage 3 · Readiness",
              title: "Portfolio & Internship Prep",
              items: ["Refine 2 end-to-end capstone projects", "Practice explaining trade-offs clearly", "Apply to entry-level internships"],
            },
          ].map((col) => (
            <div key={col.stage} className="rounded-xl border border-slate-200 bg-white p-5 space-y-3">
              <p className="text-xs font-semibold text-teal-700 uppercase tracking-wide">{col.stage}</p>
              <h3 className="text-base font-semibold text-slate-900">{col.title}</h3>
              <ul className="space-y-2 text-sm text-slate-600">
                {col.items.map((it) => (
                  <li key={it} className="flex items-start gap-2">
                    <CheckCircle2 className="h-4 w-4 text-teal-700 shrink-0 mt-0.5" />
                    <span>{it}</span>
                  </li>
                ))}
              </ul>
            </div>
          ))}
        </div>
      </section>

      {/* Privacy and Trust */}
      <section id="privacy" className="py-16 bg-slate-900 text-white">
        <div className="max-w-6xl mx-auto px-4 sm:px-6 grid md:grid-cols-3 gap-8 items-start">
          <div>
            <div className="inline-flex items-center gap-2 text-teal-300 text-xs font-semibold uppercase tracking-wider mb-3">
              <Lock className="h-4 w-4" />
              Privacy &amp; Student Control
            </div>
            <h2 className="text-2xl font-bold">Your documents stay under your control.</h2>
          </div>
          <div className="text-sm text-slate-300 space-y-2">
            <p className="font-semibold text-white">Private storage &amp; explicit review</p>
            <p>
              Uploaded transcripts and certificates are never served on public URLs. Uncertain OCR extractions are never silently treated as verified facts.
            </p>
          </div>
          <div className="text-sm text-slate-300 space-y-2">
            <p className="font-semibold text-white">Consent, export &amp; deletion</p>
            <p>
              Manage AI processing consent anytime, export your career report without raw document files, or delete your documents and account permanently.
            </p>
          </div>
        </div>
      </section>

      {/* FAQ */}
      <section id="faq" className="py-16 sm:py-20 max-w-4xl mx-auto px-4 sm:px-6">
        <h2 className="text-2xl sm:text-3xl font-bold text-slate-900 text-center mb-10">
          Frequently Asked Questions
        </h2>
        <div className="space-y-3">
          {FAQS.map((item, idx) => {
            const open = openFaq === idx;
            return (
              <div key={item.q} className="rounded-xl border border-slate-200 bg-white">
                <button
                  onClick={() => setOpenFaq(open ? null : idx)}
                  className="w-full flex items-center justify-between px-5 py-4 text-left font-medium text-slate-900 text-sm sm:text-base cursor-pointer"
                >
                  <span>{item.q}</span>
                  <ChevronDown className={`h-4 w-4 text-slate-500 transition-transform ${open ? "rotate-180" : ""}`} />
                </button>
                {open && <div className="px-5 pb-4 text-sm text-slate-600 leading-relaxed">{item.a}</div>}
              </div>
            );
          })}
        </div>
      </section>

      {/* Final CTA */}
      <section className="py-16 bg-teal-700 text-white text-center px-4">
        <div className="max-w-2xl mx-auto space-y-5">
          <Compass className="h-8 w-8 mx-auto text-teal-200" />
          <h2 className="text-2xl sm:text-3xl font-bold">Ready to map out your next step?</h2>
          <p className="text-teal-100 text-sm sm:text-base">
            Create your free student account, upload or enter your academic records, and explore your personalized roadmap.
          </p>
          <Link
            href="/auth/register"
            className="inline-flex items-center gap-2 rounded-lg bg-white text-teal-800 px-6 py-3 text-sm font-semibold hover:bg-teal-50 transition-colors"
          >
            Start My Career Journey
            <ArrowRight className="h-4 w-4" />
          </Link>
        </div>
      </section>

      {/* Footer */}
      <footer className="bg-white border-t border-slate-200 py-8 px-4 sm:px-6">
        <div className="max-w-6xl mx-auto flex flex-col sm:flex-row items-center justify-between gap-4 text-xs text-slate-500">
          <div className="flex items-center gap-2 font-medium text-slate-700">
            <GraduationCap className="h-4 w-4 text-teal-700" />
            PathFinder BD · Student Career Guidance Platform
          </div>
          <div className="flex items-center gap-5">
            <Link href="/legal/privacy" className="hover:text-slate-900">Privacy Policy</Link>
            <Link href="/legal/terms" className="hover:text-slate-900">Terms of Service</Link>
            <Link href="/auth/login" className="hover:text-slate-900">Sign in</Link>
          </div>
        </div>
      </footer>
    </div>
  );
}
