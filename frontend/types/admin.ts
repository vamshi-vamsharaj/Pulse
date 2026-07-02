import type { User } from "@/types/user";

export type AdminUser = User;

export interface AdminStats {
  total_users: number;
  active_users: number;
  total_alerts: number;
  active_alerts: number;
  triggers_today: number;
}