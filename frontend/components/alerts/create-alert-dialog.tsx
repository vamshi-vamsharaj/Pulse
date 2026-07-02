"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import type { ReactNode } from "react";
import { useState } from "react";
import { useForm } from "react-hook-form";

import { AlertFormFields } from "@/components/alerts/alert-form-fields";
import { Button } from "@/components/ui/button";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from "@/components/ui/dialog";
import { useCreateAlert } from "@/hooks/use-alerts";
import { alertCreateSchema, type AlertCreateFormValues } from "@/lib/validation/alert-schemas";

export function CreateAlertDialog({ trigger }: { trigger: ReactNode }) {
  const [open, setOpen] = useState(false);
  const createAlert = useCreateAlert();

  const {
    control,
    handleSubmit,
    reset,
    formState: { errors },
  } = useForm<AlertCreateFormValues>({
    resolver: zodResolver(alertCreateSchema),
    defaultValues: { asset_symbol: "BTC", condition: "ABOVE", target_value: "" },
  });

  function onSubmit(values: AlertCreateFormValues) {
    createAlert.mutate(values, {
      onSuccess: () => {
        setOpen(false);
        reset();
      },
    });
  }

  return (
    <Dialog
      open={open}
      onOpenChange={(next) => {
        setOpen(next);
        if (!next) reset();
      }}
    >
      <DialogTrigger asChild>{trigger}</DialogTrigger>
      <DialogContent>
        <DialogHeader>
          <DialogTitle>Create alert</DialogTitle>
          <DialogDescription>
            You&apos;ll be notified as soon as the live price crosses your target.
          </DialogDescription>
        </DialogHeader>
        <form className="space-y-4" onSubmit={handleSubmit(onSubmit)}>
          <AlertFormFields control={control} errors={errors} />
          <DialogFooter>
            <Button type="button" variant="outline" onClick={() => setOpen(false)}>
              Cancel
            </Button>
            <Button type="submit" isLoading={createAlert.isPending}>
              Create alert
            </Button>
          </DialogFooter>
        </form>
      </DialogContent>
    </Dialog>
  );
}