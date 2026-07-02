import { z } from "zod";

import { SUPPORTED_ASSET_SYMBOLS } from "@/types/alert";

export const alertCreateSchema = z.object({
  asset_symbol: z.enum(SUPPORTED_ASSET_SYMBOLS as unknown as [string, ...string[]], {
    message: "Choose an asset symbol.",
  }),
  condition: z.enum(["ABOVE", "BELOW"], {
    message: "Choose a condition.",
  }),
  target_value: z
    .string()
    .min(1, "Target price is required.")
    .refine((value) => !Number.isNaN(Number(value)) && Number(value) > 0, {
      message: "Enter a positive number.",
    }),
});

export type AlertCreateFormValues = z.infer<typeof alertCreateSchema>;

export const alertUpdateSchema = z.object({
  condition: z.enum(["ABOVE", "BELOW"]),
  target_value: z
    .string()
    .min(1, "Target price is required.")
    .refine((value) => !Number.isNaN(Number(value)) && Number(value) > 0, {
      message: "Enter a positive number.",
    }),
});

export type AlertUpdateFormValues = z.infer<typeof alertUpdateSchema>;