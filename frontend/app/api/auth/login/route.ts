import { NextRequest, NextResponse } from "next/server";

import { ACCESS_TOKEN_COOKIE, backendFetch } from "@/lib/server/backend";

export async function POST(request: NextRequest): Promise<NextResponse> {
  const credentials = await request.json();

  const { status, body } = await backendFetch("/auth/login", {
    method: "POST",
    body: credentials,
  });

  if (status !== 200) {
    return NextResponse.json(body, { status });
  }

  const envelope = body as { data: { access_token: string; expires_in: number } };
  const response = NextResponse.json(body, { status });

  response.cookies.set({
    name: ACCESS_TOKEN_COOKIE,
    value: envelope.data.access_token,
    httpOnly: true,
    secure: process.env.NODE_ENV === "production",
    sameSite: "lax",
    path: "/",
    maxAge: envelope.data.expires_in,
  });

  return response;
}