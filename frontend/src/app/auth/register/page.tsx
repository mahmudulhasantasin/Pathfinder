"use client";

import React, { useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { GraduationCap } from "lucide-react";
import { apiFetch, ApiError, setStoredToken } from "@/lib/api";
import { Alert, Button, Card, Input } from "@/components/ui/primitives";

const registerSchema = z
  .object({
    full_name: z.string().min(2, "Enter your full name"),
    email: z.string().email("Enter a valid email address"),
    password: z.string().min(8, "Password must be at least 8 characters"),
    password_confirmation: z.string().min(8, "Confirm your password"),
    terms_accepted: z.boolean().refine((v) => v === true, "You must accept the Terms & Privacy Policy"),
    ai_processing_consent: z.boolean(),
  })
  .refine((d) => d.password === d.password_confirmation, {
    message: "Passwords do not match",
    path: ["password_confirmation"],
  });

type RegisterValues = z.infer<typeof registerSchema>;

export default function RegisterPage() {
  const router = useRouter();
  const [serverError, setServerError] = useState<string | null>(null);
  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },
  } = useForm<RegisterValues>({
    resolver: zodResolver(registerSchema),
    defaultValues: { terms_accepted: false, ai_processing_consent: true },
  });

  const onSubmit = async (values: RegisterValues) => {
    setServerError(null);
    try {
      const res = await apiFetch<{ access_token: string }>("/auth/register", {
        method: "POST",
        body: JSON.stringify(values),
      });
      setStoredToken(res.access_token);
      router.push("/onboarding");
    } catch (err) {
      setServerError(err instanceof ApiError ? err.message : "Registration failed.");
    }
  };

  return (
    <div className="min-h-screen bg-slate-50 flex items-center justify-center p-4">
      <Card className="w-full max-w-md p-6 sm:p-8 space-y-6">
        <div className="text-center space-y-2">
          <Link href="/" className="inline-flex items-center gap-2 text-teal-700 font-semibold">
            <GraduationCap className="h-6 w-6" /> PathFinder BD
          </Link>
          <h1 className="text-xl font-bold text-slate-900">Create your student account</h1>
          <p className="text-xs text-slate-600">Begin your academic review and career roadmap</p>
        </div>

        {serverError && <Alert tone="error">{serverError}</Alert>}

        <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">Full Name</label>
            <Input placeholder="e.g., Tasin Rahman" {...register("full_name")} />
            {errors.full_name && <p className="text-xs text-rose-600 mt-1">{errors.full_name.message}</p>}
          </div>

          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">Email Address</label>
            <Input type="email" placeholder="student@example.com" {...register("email")} />
            {errors.email && <p className="text-xs text-rose-600 mt-1">{errors.email.message}</p>}
          </div>

          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">Password</label>
            <Input type="password" placeholder="At least 8 characters" {...register("password")} />
            {errors.password && <p className="text-xs text-rose-600 mt-1">{errors.password.message}</p>}
          </div>

          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">Confirm Password</label>
            <Input type="password" placeholder="Re-enter password" {...register("password_confirmation")} />
            {errors.password_confirmation && (
              <p className="text-xs text-rose-600 mt-1">{errors.password_confirmation.message}</p>
            )}
          </div>

          <div className="space-y-2.5 pt-1">
            <label className="flex items-start gap-2.5 text-xs text-slate-700 cursor-pointer">
              <input type="checkbox" className="mt-0.5 rounded border-slate-300" {...register("terms_accepted")} />
              <span>
                I accept the{" "}
                <Link href="/legal/terms" className="text-teal-700 underline">Terms of Service</Link> and{" "}
                <Link href="/legal/privacy" className="text-teal-700 underline">Privacy Policy</Link>.
              </span>
            </label>
            {errors.terms_accepted && <p className="text-xs text-rose-600">{errors.terms_accepted.message}</p>}

            <label className="flex items-start gap-2.5 text-xs text-slate-600 cursor-pointer">
              <input type="checkbox" className="mt-0.5 rounded border-slate-300" {...register("ai_processing_consent")} />
              <span>
                Allow Gemini AI analysis of my verified profile &amp; consented documents for career guidance (can be changed anytime).
              </span>
            </label>
          </div>

          <Button type="submit" disabled={isSubmitting} className="w-full">
            {isSubmitting ? "Creating account..." : "Create Account"}
          </Button>
        </form>

        <p className="text-center text-xs text-slate-600">
          Already have an account?{" "}
          <Link href="/auth/login" className="font-semibold text-teal-700 hover:underline">
            Sign in
          </Link>
        </p>
      </Card>
    </div>
  );
}
