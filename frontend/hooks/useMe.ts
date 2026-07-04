import { useQuery } from "@tanstack/react-query";

import { api } from "@/lib/api";

export interface MeOut {
  id: string;
  email: string;
  name: string;
  is_demo: boolean;
  created_at: string;
  demo_mode: boolean;
}

export function useMe() {
  return useQuery({
    queryKey: ["me"],
    queryFn: () => api.get<MeOut>("/me"),
  });
}
