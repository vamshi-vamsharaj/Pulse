import { apiClient } from "@/lib/api-client";
import type { ApiSuccessEnvelope } from "@/types/api";
import type { User } from "@/types/user";

export interface LoginInput {
  email: string;
  password: string;
}

export interface RegisterInput {
  email: string;
  password: string;
}

export const authService = {
  async login(input: LoginInput): Promise<void> {
    await apiClient.post<ApiSuccessEnvelope<{ access_token: string }>>(
      "/auth/login",
      input,
    );
  },

  async register(input: RegisterInput): Promise<User> {
    const response = await apiClient.post<ApiSuccessEnvelope<User>>(
      "/auth/register",
      input,
    );
    return response.data.data;
  },

  async logout(): Promise<void> {
    await apiClient.post("/auth/logout");
  },

  async me(): Promise<User> {
    const response = await apiClient.get<ApiSuccessEnvelope<User>>("/auth/me");
    return response.data.data;
  },
};