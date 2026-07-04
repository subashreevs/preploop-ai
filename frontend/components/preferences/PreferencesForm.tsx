"use client";

import { Button } from "@/components/ui/Button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/Card";
import { useDeletePreference, useUpdatePreference } from "@/hooks/usePreferences";
import type { UserPreference } from "@/lib/types";

export function PreferencesForm({ preferences }: { preferences: UserPreference[] }) {
  const update = useUpdatePreference();
  const remove = useDeletePreference();

  return (
    <div className="space-y-3">
      {preferences.map((pref) => (
        <Card key={pref.id}>
          <CardHeader>
            <CardTitle className="capitalize">{pref.key.replace(/_/g, " ")}</CardTitle>
          </CardHeader>
          <CardContent className="space-y-2">
            <textarea
              className="w-full rounded-md border border-border bg-background p-2 font-mono text-xs"
              rows={3}
              defaultValue={JSON.stringify(pref.value, null, 2)}
              onBlur={(e) => {
                try {
                  const value = JSON.parse(e.target.value);
                  update.mutate({ id: pref.id, value });
                } catch {
                  // ignore invalid JSON until the user fixes it
                }
              }}
            />
            <Button variant="destructive" onClick={() => remove.mutate(pref.id)}>
              Remove
            </Button>
          </CardContent>
        </Card>
      ))}
    </div>
  );
}
