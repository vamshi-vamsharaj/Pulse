"use client";

import axios, { type AxiosError } from "axios";

import { ApiError, type ApiErrorEnvelope } from "@/types/api";

/**
 * Every call goes to a same-origin Next.js Route Handler, never directly to
 * FastAPI. The browser automatically attaches the httpOnly access-token
 * cookie on same-origin requests — JS never touches the token itself.
 */
export const apiClient = axios.create({
  baseURL: "/api",
  withCredentials: true,
});

apiClient.interceptors.response.use(
  (response) => response,
  (error: AxiosError<ApiErrorEnvelope>) => {
    if (error.response) {
      const { status, data } = error.response;
      const message = data?.message ?? "Something went wrong. Please try again.";
      const errors = data?.errors ?? [];

      if (status === 401 && typeof window !== "undefined") {
        const isAuthRoute = window.location.pathname.startsWith("/login");
        if (!isAuthRoute) {
          window.location.href = "/login?expired=1";
        }
      }

      return Promise.reject(new ApiError(status, message, errors));
    }

    return Promise.reject(new ApiError(0, "Network error. Check your connection."));
  },
);