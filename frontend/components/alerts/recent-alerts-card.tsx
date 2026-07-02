import type { UseQueryResult } from "@tanstack/react-query";
import { Bell } from "lucide-react";
import Link from "next/link";

import { StatusBadge } from "@/components/alerts/status-badge";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { EmptyState } from "@/components/shared/empty-state";
import { formatCurrency, formatRelativeTime } from "@/lib/utils";
import type { Alert } from "@/types/alert";
import type { ApiPaginatedEnvelope } from "@/types/api";

export function RecentAlertsCard({
  query,
}: {
  query: UseQueryResult<ApiPaginatedEnvelope<Alert>>;
}) {
  return (
    <Card>
      <CardHeader>
        <CardTitle>Recent alerts</CardTitle>
      </CardHeader>
      <CardContent>
        {query.isLoading ? (
          <div className="space-y-3">
            {Array.from({ length: 3 }).map((_, index) => (
              <Skeleton key={index} className="h-12 w-full" />
            ))}
          </div>
        ) : query.data && query.data.data.length > 0 ? (
          <ul className="divide-y divide-border">
            {query.data.data.map((alert) => (
              <li key={alert.id}>
                <Link
                  href={`/alerts/${alert.id}`}
                  className="flex items-center justify-between py-3 transition-colors hover:bg-accent/50 -mx-2 px-2 rounded-md"
                >
                  <div>
                    <p className="text-sm font-medium">
                      {alert.asset_symbol} {alert.condition === "ABOVE" ? "above" : "below"}{" "}
                      <span className="font-tabular">{formatCurrency(alert.target_value)}</span>
                    </p>
                    <p className="text-xs text-muted-foreground">
                      {formatRelativeTime(alert.created_at)}
                    </p>
                  </div>
                  <StatusBadge status={alert.status} />
                </Link>
              </li>
            ))}
          </ul>
        ) : (
          <EmptyState
            icon={Bell}
            title="No alerts yet"
            description="Create your first alert to start tracking a live price."
          />
        )}
      </CardContent>
    </Card>
  );
}