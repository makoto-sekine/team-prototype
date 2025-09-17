export interface Message {
  id: string;
  sessionId: string;
  sender: 'user' | 'ai';
  content: string;
  type: 'text' | 'file' | 'download_link';
  fileUrl?: string | null;
  fileName?: string | null;
  timestamp: string;
}

export interface ChatSession {
  id: string;
  userId: string;
  scenarioId: string;
  status: 'started' | 'in_progress' | 'completed' | 'failed';
  startedAt: string;
  completedAt?: string | null;
  lastActivityAt: string;
  submittedFileUrl?: string | null;
  feedback?: string | null;
  score?: number | null;
}

export interface ChatState {
  messages: Message[];
  currentSession: ChatSession | null;
  loading: boolean;
  error: string | null;
}