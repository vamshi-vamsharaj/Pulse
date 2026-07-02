import { NextResponse } from "next/server";

import { ACCESS_TOKEN_COOKIE } from "@/lib/server/backend";

export async function POST(): Promise<NextResponse> {
  const response = NextResponse.json({ success: true, message: "Logged out." });
  response.cookies.set({
    name: ACCESS_TOKEN_COOKIE,
    value: "",
    httpOnly: true,
    secure: process.env.NODE_ENV === "production",
    sameSite: "lax",
    path: "/",
    maxAge: 0,
  });
  return response;
}