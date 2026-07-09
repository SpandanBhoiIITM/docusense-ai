import { describe, it, expect } from "vitest";
import { render, screen } from "@testing-library/react";
import { StatusBadge } from "./status-badge";

describe("StatusBadge", () => {
  it("renders the human-readable label for each backend status value", () => {
    // These five strings are an exact contract with the backend's
    // DocumentStatus enum (see app/models/document.py) — if the backend adds
    // or renames a status, this test should be the thing that fails first,
    // not a silent blank badge in production.
    const cases: Array<[string, string]> = [
      ["pending", "Pending"],
      ["processing", "Processing"],
      ["completed", "Completed"],
      ["failed", "Failed"],
      ["needs_review", "Needs review"],
    ];

    cases.forEach(([status, label]) => {
      const { unmount } = render(<StatusBadge status={status as any} />);
      expect(screen.getByText(label)).toBeInTheDocument();
      unmount();
    });
  });
});
