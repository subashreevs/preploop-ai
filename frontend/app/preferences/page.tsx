"use client";

import { PreferencesForm } from "@/components/preferences/PreferencesForm";
import { usePreferences } from "@/hooks/usePreferences";

export default function PreferencesPage() {
  const { data, isLoading, isError } = usePreferences();

  if (isLoading) return <p className="text-sm text-muted-foreground">Loading preferences...</p>;
  if (isError || !data) return <p className="text-sm text-red-600">Could not load preferences.</p>;

  return (
    <div className="space-y-4">
      <h1 className="text-2xl font-semibold">Preferences</h1>
      <PreferencesForm preferences={data} />
    </div>
  );
}
