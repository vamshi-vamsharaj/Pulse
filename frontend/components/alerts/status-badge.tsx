import { CheckCircle2, CircleDot, XCircle } from "lucide-react";

import { Badge } from "@/components/ui/badge";
import type { AlertStatus } from "@/types/alert";

const STATUS_CONFIG: Record<AlertStatus, { label: string; variant: "success" | "secondary" | "destructive"; icon: typeof CircleDot }> = {
  ACTIVE: { label: "Active", variant: "secondary", icon: CircleDot },
  TRIGGERED: { label: "Triggered", variant: "success", icon: CheckCircle2 },
  CANCELLED: { label: "Cancelled", variant: "destructive", icon: XCircle },
};

export function StatusBadge({ status }: { status: AlertStatus }) {
  const config = STATUS_CONFIG[status];
  const Icon = config.icon;
  return (
    <Badge variant={config.variant}>
      <Icon className="h-3 w-3" />
      {config.label}
    </Badge>
  );
}