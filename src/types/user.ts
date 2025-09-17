export interface User {
  uid: string;
  email: string;
  displayName: string;
  photoURL: string | null;
  createdAt: string;
  lastLoginAt: string;
  currentScenario?: string | null;
}

export interface AuthState {
  user: User | null;
  loading: boolean;
  error: string | null;
}