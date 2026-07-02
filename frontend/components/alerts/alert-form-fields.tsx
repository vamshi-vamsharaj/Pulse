"use client";

import type { Control, FieldValues, Path } from "react-hook-form";
import { Controller } from "react-hook-form";

import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { SUPPORTED_ASSET_SYMBOLS } from "@/types/alert";

interface AlertFormFieldsProps<T extends FieldValues> {
  control: Control<T>;
  errors: Partial<Record<string, { message?: string }>>;
  showAssetSymbol?: boolean;
}

export function AlertFormFields<T extends FieldValues>({
  control,
  errors,
  showAssetSymbol = true,
}: AlertFormFieldsProps<T>) {
  return (
    <div className="space-y-4">
      {showAssetSymbol && (
        <div className="space-y-1.5">
          <Label htmlFor="asset_symbol">Asset</Label>
          <Controller
            name={"asset_symbol" as Path<T>}
            control={control}
            render={({ field }) => (
              <Select onValueChange={field.onChange} value={field.value}>
                <SelectTrigger id="asset_symbol">
                  <SelectValue placeholder="Select an asset" />
                </SelectTrigger>
                <SelectContent>
                  {SUPPORTED_ASSET_SYMBOLS.map((symbol) => (
                    <SelectItem key={symbol} value={symbol}>
                      {symbol}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            )}
          />
          {errors.asset_symbol && (
            <p className="text-xs text-destructive">{errors.asset_symbol.message}</p>
          )}
        </div>
      )}

      <div className="space-y-1.5">
        <Label htmlFor="condition">Condition</Label>
        <Controller
          name={"condition" as Path<T>}
          control={control}
          render={({ field }) => (
            <Select onValueChange={field.onChange} value={field.value}>
              <SelectTrigger id="condition">
                <SelectValue placeholder="Select a condition" />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="ABOVE">Price goes above</SelectItem>
                <SelectItem value="BELOW">Price goes below</SelectItem>
              </SelectContent>
            </Select>
          )}
        />
        {errors.condition && <p className="text-xs text-destructive">{errors.condition.message}</p>}
      </div>

      <div className="space-y-1.5">
        <Label htmlFor="target_value">Target price (USD)</Label>
        <Controller
          name={"target_value" as Path<T>}
          control={control}
          render={({ field }) => (
            <Input id="target_value" inputMode="decimal" placeholder="50000" {...field} />
          )}
        />
        {errors.target_value && (
          <p className="text-xs text-destructive">{errors.target_value.message}</p>
        )}
      </div>
    </div>
  );
}