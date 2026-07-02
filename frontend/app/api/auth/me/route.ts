import { NextRequest, NextResponse } from "next/server";

import { ACCESS_TOKEN_COOKIE, backendFetch } from "@/lib/server/backend";

export async function GET(request: NextRequest): Promise<NextResponse> {
  const token = request.cookies.get(ACCESS_TOKEN_COOKIE)?.value;
  if (!token) {
    return NextResponse.json(
      { success: false, message: "Not authenticated.", errors: [] },
      { status: 401 },
    );
  }

  const { status, body } = await backendFetch("/auth/me", { token });
  return NextResponse.json(body, { status });
}