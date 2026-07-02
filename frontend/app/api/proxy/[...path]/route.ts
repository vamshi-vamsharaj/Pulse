import { NextRequest, NextResponse } from "next/server";

import { ACCESS_TOKEN_COOKIE, backendFetch } from "@/lib/server/backend";

interface RouteContext {
  params: Promise<{ path: string[] }>;
}

async function handle(request: NextRequest, context: RouteContext): Promise<NextResponse> {
  const { path } = await context.params;
  const token = request.cookies.get(ACCESS_TOKEN_COOKIE)?.value;

  if (!token) {
    return NextResponse.json(
      { success: false, message: "Not authenticated.", errors: [] },
      { status: 401 },
    );
  }

  let requestBody: unknown;
  if (request.method !== "GET" && request.method !== "DELETE") {
    const text = await request.text();
    requestBody = text ? JSON.parse(text) : undefined;
  }

  const { status, body } = await backendFetch(`/${path.join("/")}`, {
    method: request.method,
    body: requestBody,
    token,
    searchParams: request.nextUrl.searchParams,
  });

  if (status === 204) {
    return new NextResponse(null, { status: 204 });
  }

  return NextResponse.json(body, { status });
}

export {
  handle as GET,
  handle as POST,
  handle as PATCH,
  handle as DELETE,
  handle as PUT,
};