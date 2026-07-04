"use client";

import { AgentLogTimeline } from "@/components/shared/AgentLogTimeline";
import { FollowUpsDue } from "@/components/dashboard/FollowUpsDue";
import { NeedsReplyList } from "@/components/dashboard/NeedsReplyList";
import { SyncBar } from "@/components/dashboard/SyncBar";
import { ThankYouDrafts } from "@/components/dashboard/ThankYouDrafts";
import { TodayPanel } from "@/components/dashboard/TodayPanel";
import { UpcomingMeetings } from "@/components/dashboard/UpcomingMeetings";
import { WaitingOnOthersList } from "@/components/dashboard/WaitingOnOthersList";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/Card";
import { useDashboard } from "@/hooks/useDashboard";

export default function DashboardPage() {
  const { data, isLoading, isError } = useDashboard();

  if (isLoading) return <p className="text-sm text-muted-foreground">Loading dashboard...</p>;
  if (isError || !data)
    return <p className="text-sm text-red-600">Could not load dashboard. Is the backend running?</p>;

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <h1 className="text-2xl font-semibold">Dashboard</h1>
        <SyncBar />
      </div>
      <div className="grid grid-cols-1 gap-4 md:grid-cols-2 xl:grid-cols-3">
        <TodayPanel events={data.today} />
        <UpcomingMeetings events={data.upcoming_meetings} />
        <NeedsReplyList threads={data.needs_reply} />
        <WaitingOnOthersList threads={data.waiting_on_others} />
        <ThankYouDrafts actions={data.thank_you_drafts} />
        <FollowUpsDue followups={data.followups_due} />
      </div>
      <Card>
        <CardHeader>
          <CardTitle>Agent Activity Log</CardTitle>
        </CardHeader>
        <CardContent>
          <AgentLogTimeline logs={data.agent_activity} />
        </CardContent>
      </Card>
    </div>
  );
}
