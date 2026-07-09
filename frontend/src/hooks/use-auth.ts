"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useRouter } from "next/navigation";
import { toast } from "sonner";
import { apiClient } from "@/lib/api-client";
import { setTokens, clearTokens, getTokens } from "@/lib/auth";
import type { User } from "@/types";

interface LoginPayload {
  email: string;
  password: string;
}

interface SignupPayload extends LoginPayload {
  full_name: string;
}

export function useLogin() {
  const router = useRouter();
  return useMutation({
    mutationFn: async (payload: LoginPayload) => {
      const { data } = await apiClient.post("/auth/login", payload);
      return data;
    },
    onSuccess: (tokens) => {
      setTokens(tokens);
      toast.success("Welcome back.");
      router.push("/dashboard");
    },
    onError: () => {
      toast.error("Incorrect email or password.");
    },
  });
}

export function useSignup() {
  const router = useRouter();
  return useMutation({
    mutationFn: async (payload: SignupPayload) => {
      const { data } = await apiClient.post("/auth/signup", payload);
      return data;
    },
    onSuccess: () => {
      toast.success("Account created. Please log in.");
      router.push("/login");
    },
    onError: (error: any) => {
      const detail = error?.response?.data?.detail;
      toast.error(detail || "Could not create account.");
    },
  });
}

export function useCurrentUser() {
  return useQuery<User>({
    queryKey: ["current-user"],
    queryFn: async () => {
      const { data } = await apiClient.get("/auth/me");
      return data;
    },
    enabled: !!getTokens(),
    retry: false,
  });
}

export function useLogout() {
  const router = useRouter();
  const queryClient = useQueryClient();
  return () => {
    const tokens = getTokens();
    if (tokens?.refresh_token) {
      // Fire-and-forget — we clear local tokens regardless of whether the
      // server-side revoke call succeeds, since the user's intent (log out
      // on this device) should never be blocked by a network hiccup.
      apiClient.post("/auth/logout", { refresh_token: tokens.refresh_token }).catch(() => {});
    }
    clearTokens();
    queryClient.clear();
    router.push("/login");
  };
}
