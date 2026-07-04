"use client";

import { useParams } from "next/navigation";

import { PrepBriefView } from "@/components/shared/PrepBriefView";
import { usePrepBrief } from "@/hooks/usePrepBriefs";

export default function PrepBriefDetailPage() {
  const params = useParams<{ briefId: string }>();
  const { data, isLoading, isError } = usePrepBrief(params.briefId);

  if (isLoading) return <p className="text-sm text-muted-foreground">Loading prep brief...</p>;
  if (isError || !data) return <p className="text-sm text-red-600">Could not load prep brief.</p>;

  return <PrepBriefView brief={data} />;
}
