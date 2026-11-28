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

const loginSchema = z.object({
  email: z.string().email("Enter a valid email"),
  password: z.string().min(1, "Password is required"),
});

type LoginValues = z.infer<typeof loginSchema>;

export default function LoginPage() {
  const router = useRouter();
  const [serverError, setServerError] = useState<string | null>(null);
  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },
  } = useForm<LoginValues>({ resolver: zodResolver(loginSchema) });

  const onSubmit = async (values: LoginValues) => {
    setServerError(null);
    try {
      const res = await apiFetch<{ access_token: string; onboarding_completed: boolean }>("/auth/login", {
        method: "POST",
        body: JSON.stringify(values),
      });
      setStoredToken(res.access_token);
      router.push(res.onboarding_completed ? "/dashboard" : "/onboarding");
    } catch (err) {
      setServerError(err instanceof ApiError ? err.message : "Could not sign in.");
    }
  };

  return (
    <div className="min-h-screen bg-slate-50 flex items-center justify-center p-4">
      <Card className="w-full max-w-md p-6 sm:p-8 space-y-6">
        <div className="text-center space-y-2">
          <Link href="/" className="inline-flex items-center gap-2 text-teal-700 font-semibold">
            <GraduationCap className="h-6 w-6" /> PathFinder BD
          </Link>
          <h1 className="text-xl font-bold text-slate-900">Sign in to continue</h1>
          <p className="text-xs text-slate-600">Access your verified profile, roadmap, and Career Copilot</p>
        </div>

        {serverError && <Alert tone="error">{serverError}</Alert>}

        <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">Email Address</label>
            <Input type="email" placeholder="student@example.com" {...register("email")} />
            {errors.email && <p className="text-xs text-rose-600 mt-1">{errors.email.message}</p>}
          </div>

          <div>
            <div className="flex items-center justify-between mb-1">
              <label className="block text-xs font-medium text-slate-700">Password</label>
              <Link href="/auth/forgot-password" className="text-xs text-teal-700 hover:underline">
                Forgot password?
              </Link>
            </div>
            <Input type="password" placeholder="Enter password" {...register("password")} />
            {errors.password && <p className="text-xs text-rose-600 mt-1">{errors.password.message}</p>}
          </div>

          <Button type="submit" disabled={isSubmitting} className="w-full">
            {isSubmitting ? "Signing in..." : "Sign in"}
          </Button>
        </form>

        <p className="text-center text-xs text-slate-600">
          New here?{" "}
          <Link href="/auth/register" className="font-semibold text-teal-700 hover:underline">
            Create an account
          </Link>
        </p>
      </Card>
    </div>
  );
}
