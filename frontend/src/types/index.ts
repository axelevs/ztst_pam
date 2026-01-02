// User types
export interface User {
  id: number;
  username: string;
  email: string;
  full_name: string;
  is_active: boolean;
  is_admin: boolean;
  mfa_enabled: boolean;
  created_at: string;
  last_login?: string;
}

// Auth types
export interface LoginRequest {
  username: string;
  password: string;
}

export interface LoginResponse {
  access_token: string;
  refresh_token: string;
  token_type: string;
  user: User;
}

export interface AuthState {
  user: User | null;
  accessToken: string | null;
  refreshToken: string | null;
  isAuthenticated: boolean;
}

// Server types
export interface Server {
  id: number;
  name: string;
  hostname: string;
  ip_address?: string;
  port: number;
  protocol: 'SSH' | 'RDP';
  description?: string;
  is_active: boolean;
  created_at: string;
}

// Session types
export interface Session {
  id: string;
  user_id: number;
  server_id: number;
  protocol: string;
  status: 'connecting' | 'active' | 'disconnected' | 'terminated' | 'failed';
  source_ip: string;
  started_at: string;
  ended_at?: string;
  duration_seconds?: number;
  mfa_verified: boolean;
}

// API Response types
export interface ApiError {
  detail: string;
}

export interface HealthResponse {
  status: string;
  app_name: string;
  environment: string;
  version: string;
}
