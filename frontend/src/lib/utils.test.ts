import { describe, it, expect } from "vitest";
import { cn } from "@/lib/utils";

describe("cn", () => {
  it("merges plain class strings", () => {
    expect(cn("text-sm", "font-bold")).toBe("text-sm font-bold");
  });

  it("resolves conflicting tailwind classes to the last one", () => {
    // This is the entire reason to use tailwind-merge instead of plain clsx:
    // "px-2 px-4" would otherwise leave both classes in the string and let
    // CSS source order (not intent) decide which one wins.
    expect(cn("px-2", "px-4")).toBe("px-4");
  });

  it("drops falsy values", () => {
    expect(cn("text-sm", false && "hidden", undefined, "font-bold")).toBe("text-sm font-bold");
  });
});
