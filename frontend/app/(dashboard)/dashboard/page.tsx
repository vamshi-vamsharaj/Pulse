"use client";

import { Bell, CheckCircle2, ListChecks, Plus } from "lucide-react";
import Link from "next/link";

import { CreateAlertDialog } from "@/components/alerts/create-alert-dialog";
import { RecentAlertsCard } from "@/components/alerts/recent-alerts-card";
import { Button } from "@/components/ui/button";
import { StatCard } from "@/components/shared/stat-card";
import { useAlerts } from "@/hooks/use-alerts";

export default function DashboardPage() {
  const activeQuery = useAlerts({ status: "ACTIVE", page: 1, page_size: 1 });
  const triggeredQuery = useAlerts({ status: "TRIGGERED", page: 1, page_size: 1 });
  const allQuery = useAlerts({ page: 1, page_size: 1 });
  const recentQuery = useAlerts({ page: 1, page_size: 5, sort: "-created_at" });

  return (
    <div className="space-y-6 animate-fade-in">
      <div className="flex flex-col justify-between gap-3 sm:flex-row sm:items-center">
        <div>
          <h1 className="text-xl font-semibold tracking-tight">Dashboard</h1>
          <p className="text-sm text-muted-foreground">
            An overview of your market alerts and recent activity.
          </p>
        </div>
        <CreateAlertDialog
          trigger={
            <Button>
              <Plus className="h-4 w-4" />
              New alert
            </Button>
          }
        />
      </div>

      <div className="grid gap-4 sm:grid-cols-3">
        <StatCard
          label="Total alerts"
          value={allQuery.data?.meta.total ?? 0}
          icon={ListChecks}
          isLoading={allQuery.isLoading}
        />
        <StatCard
          label="Active"
          value={activeQuery.data?.meta.total ?? 0}
          icon={Bell}
          isLoading={activeQuery.isLoading}
        />
        <StatCard
          label="Triggered"
          value={triggeredQuery.data?.meta.total ?? 0}
          icon={CheckCircle2}
          accent="success"
          isLoading={triggeredQuery.isLoading}
        />
      </div>

      <RecentAlertsCard query={recentQuery} />

      <div className="flex justify-end">
        <Button variant="link" asChild>
          <Link href="/alerts">View all alerts →</Link>
        </Button>
      </div>
    </div>
  );
}