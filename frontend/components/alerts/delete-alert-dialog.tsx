"use client";

import type { ReactNode } from "react";

import {
  AlertDialog,
  AlertDialogAction,
  AlertDialogCancel,
  AlertDialogContent,
  AlertDialogDescription,
  AlertDialogFooter,
  AlertDialogHeader,
  AlertDialogTitle,
  AlertDialogTrigger,
} from "@/components/ui/alert-dialog";
import { useCancelAlert } from "@/hooks/use-alerts";
import type { Alert } from "@/types/alert";

export function DeleteAlertDialog({ alert, trigger }: { alert: Alert; trigger: ReactNode }) {
  const cancelAlert = useCancelAlert();

  return (
    <AlertDialog>
      <AlertDialogTrigger asChild>{trigger}</AlertDialogTrigger>
      <AlertDialogContent>
        <AlertDialogHeader>
          <AlertDialogTitle>Cancel this alert?</AlertDialogTitle>
          <AlertDialogDescription>
            Your {alert.asset_symbol} alert will stop being evaluated. This can&apos;t be undone,
            but its trigger history will be preserved.
          </AlertDialogDescription>
        </AlertDialogHeader>
        <AlertDialogFooter>
          <AlertDialogCancel>Keep alert</AlertDialogCancel>
          <AlertDialogAction onClick={() => cancelAlert.mutate(alert.id)}>
            Cancel alert
          </AlertDialogAction>
        </AlertDialogFooter>
      </AlertDialogContent>
    </AlertDialog>
  );
}