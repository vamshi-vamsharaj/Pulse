import { NextRequest, NextResponse } from "next/server";

import { backendFetch } from "@/lib/server/backend";

export async function POST(request: NextRequest): Promise<NextResponse> {
  const payload = await request.json();
  const { status, body } = await backendFetch("/auth/register", {
    method: "POST",
    body: payload,
  });
  return NextResponse.json(body, { status });
}