import Link from "next/link";
import { FileScan, ScanLine, ShieldCheck, Search } from "lucide-react";
import { Button } from "@/components/ui/button";

export default function LandingPage() {
  return (
    <div className="min-h-screen bg-navy-950 text-slate-100">
      <header className="mx-auto flex max-w-6xl items-center justify-between px-6 py-6">
        <div className="flex items-center gap-2">
          <FileScan className="h-6 w-6 text-teal-400" />
          <span className="font-display text-lg font-semibold">DocuSense AI</span>
        </div>
        <div className="flex gap-3">
          <Link href="/login"><Button variant="ghost" className="text-slate-200">Sign in</Button></Link>
          <Link href="/signup"><Button variant="accent">Get started</Button></Link>
        </div>
      </header>

      <section className="relative mx-auto max-w-4xl px-6 py-24 text-center">
        <div className="pointer-events-none absolute inset-x-0 top-0 h-px w-full overflow-hidden">
          <div className="h-px w-full animate-scan bg-gradient-to-r from-transparent via-teal-400 to-transparent" />
        </div>
        <h1 className="font-display text-4xl font-semibold leading-tight sm:text-5xl">
          Stop reading invoices by hand.
          <br />
          <span className="text-teal-400">Let the platform do it.</span>
        </h1>
        <p className="mx-auto mt-5 max-w-xl text-slate-400">
          DocuSense AI classifies, extracts, and indexes your invoices, contracts, and resumes
          automatically — with a human review queue for anything the model isn&apos;t confident about.
        </p>
        <div className="mt-8 flex justify-center gap-3">
          <Link href="/signup"><Button variant="accent" size="lg">Start free</Button></Link>
          <Link href="/login"><Button variant="outline" size="lg" className="border-navy-700 text-slate-200">Sign in</Button></Link>
        </div>
      </section>

      <section className="mx-auto grid max-w-5xl gap-6 px-6 pb-24 sm:grid-cols-3">
        <FeatureCard
          icon={ScanLine}
          title="OCR + LLM extraction"
          description="Native text extraction for digital PDFs, automatic OCR fallback for scans."
        />
        <FeatureCard
          icon={Search}
          title="Semantic search"
          description="Ask questions in plain English across every document you've processed."
        />
        <FeatureCard
          icon={ShieldCheck}
          title="Human-in-the-loop"
          description="Low-confidence extractions route to a review queue instead of guessing."
        />
      </section>
    </div>
  );
}

function FeatureCard({ icon: Icon, title, description }: { icon: any; title: string; description: string }) {
  return (
    <div className="rounded-lg border border-navy-800 bg-navy-900 p-6">
      <Icon className="h-5 w-5 text-teal-400" />
      <h3 className="mt-3 font-display text-base font-semibold text-slate-50">{title}</h3>
      <p className="mt-1 text-sm text-slate-400">{description}</p>
    </div>
  );
}
