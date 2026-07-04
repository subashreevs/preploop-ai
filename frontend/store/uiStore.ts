import { create } from "zustand";

import type { EmailCategory } from "@/lib/types";

interface UiState {
  activeEmailCategoryFilter: EmailCategory | "all";
  setActiveEmailCategoryFilter: (category: EmailCategory | "all") => void;
  selectedThreadId: string | null;
  setSelectedThreadId: (id: string | null) => void;
}

export const useUiStore = create<UiState>((set) => ({
  activeEmailCategoryFilter: "all",
  setActiveEmailCategoryFilter: (category) => set({ activeEmailCategoryFilter: category }),
  selectedThreadId: null,
  setSelectedThreadId: (id) => set({ selectedThreadId: id }),
}));
