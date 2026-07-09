"use client";

import { useState } from "react";
import { Search as SearchIcon, Sparkles } from "lucide-react";
import { useSearch } from "@/hooks/use-dashboard";
import { Input } from "@/components/ui/input";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { StatusBadge } from "@/components/documents/status-badge";
import { cn } from "@/lib/utils";

export default function SearchPage() {
  const [inputValue, setInputValue] = useState("");
  const [query, setQuery] = useState("");
  const [mode, setMode] = useState<"fulltext" | "semantic">("fulltext");
  const { data, isFetching } = useSearch(query, mode);

  function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setQuery(inputValue);
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="font-display text-2xl font-semibold text-navy-900 dark:text-slate-50">Search</h1>
        <p className="text-sm text-slate-500 dark:text-slate-400">
          Find documents by keyword, or ask a natural-language question with semantic search.
        </p>
      </div>

      <form onSubmit={handleSubmit} className="flex gap-2">
        <Input
          value={inputValue}
          onChange={(e) => setInputValue(e.target.value)}
          placeholder={mode === "semantic" ? "e.g. contracts expiring this quarter" : "Search filename or content…"}
          className="flex-1"
        />
        <Button type="submit" disabled={isFetching}>
          <SearchIcon className="h-4 w-4" />
          Search
        </Button>
      </form>

      <div className="flex gap-2">
        <button
          onClick={() => setMode("fulltext")}
          className={cn(
            "rounded-full px-3 py-1 text-xs font-medium",
            mode === "fulltext" ? "bg-navy-700 text-white" : "bg-slate-100 text-slate-600 dark:bg-navy-800 dark:text-slate-300"
          )}
        >
          Full text
        </button>
        <button
          onClick={() => setMode("semantic")}
          className={cn(
            "flex items-center gap-1 rounded-full px-3 py-1 text-xs font-medium",
            mode === "semantic" ? "bg-teal-500 text-navy-950" : "bg-slate-100 text-slate-600 dark:bg-navy-800 dark:text-slate-300"
          )}
        >
          <Sparkles className="h-3 w-3" />
          Semantic
        </button>
      </div>

      <div className="space-y-2">
        {data?.results.length === 0 && (
          <p className="text-sm text-slate-400">No results for &quot;{data.query}&quot;.</p>
        )}
        {data?.results.map((result) => (
          <Card key={result.document_id}>
            <CardContent className="py-3">
              <div className="flex items-center justify-between">
                <p className="text-sm font-medium text-navy-900 dark:text-slate-100">
                  {result.original_filename}
                </p>
                <div className="flex items-center gap-2">
                  {result.relevance_score !== null && (
                    <span className="font-mono text-xs text-slate-400">
                      {(result.relevance_score * 100).toFixed(0)}% match
                    </span>
                  )}
                  <StatusBadge status={result.status} />
                </div>
              </div>
              {result.summary && (
                <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">{result.summary}</p>
              )}
            </CardContent>
          </Card>
        ))}
      </div>
    </div>
  );
}
