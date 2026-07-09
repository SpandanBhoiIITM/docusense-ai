"use client";

import { useState } from "react";
import Link from "next/link";
import { useSignup } from "@/hooks/use-auth";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Card, CardContent } from "@/components/ui/card";

export default function SignupPage() {
  const [fullName, setFullName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const signup = useSignup();

  function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    signup.mutate({ full_name: fullName, email, password });
  }

  return (
    <div className="flex min-h-screen items-center justify-center bg-navy-950 px-4">
      <Card className="w-full max-w-sm bg-navy-900 border-navy-800">
        <CardContent className="pt-8">
          <h1 className="font-display text-2xl font-semibold text-slate-50">Create your account</h1>
          <p className="mt-1 text-sm text-slate-400">Start automating document processing</p>

          <form onSubmit={handleSubmit} className="mt-6 space-y-4">
            <div>
              <label htmlFor="full_name" className="mb-1 block text-sm text-slate-300">Full name</label>
              <Input id="full_name" required value={fullName} onChange={(e) => setFullName(e.target.value)}
                     className="bg-navy-950 border-navy-700 text-slate-100" />
            </div>
            <div>
              <label htmlFor="email" className="mb-1 block text-sm text-slate-300">Work email</label>
              <Input id="email" type="email" required value={email} onChange={(e) => setEmail(e.target.value)}
                     className="bg-navy-950 border-navy-700 text-slate-100" placeholder="you@company.com" />
            </div>
            <div>
              <label htmlFor="password" className="mb-1 block text-sm text-slate-300">Password</label>
              <Input id="password" type="password" required minLength={8} value={password}
                     onChange={(e) => setPassword(e.target.value)}
                     className="bg-navy-950 border-navy-700 text-slate-100" />
              <p className="mt-1 text-xs text-slate-500">At least 8 characters, including one digit.</p>
            </div>
            <Button type="submit" variant="accent" className="w-full" disabled={signup.isPending}>
              {signup.isPending ? "Creating account…" : "Create account"}
            </Button>
          </form>

          <p className="mt-6 text-center text-sm text-slate-400">
            Already have an account?{" "}
            <Link href="/login" className="text-teal-400 hover:underline">Sign in</Link>
          </p>
        </CardContent>
      </Card>
    </div>
  );
}
