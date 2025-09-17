import { User } from './user';
import { Message, ChatSession } from './chat';
import { FileValidation, DownloadLink } from './file';

// 認証フック
export interface UseAuthReturn {
  user: User | null;
  loading: boolean;
  error: string | null;
  signIn: () => Promise<void>;
  signOut: () => Promise<void>;
}

// チャットフック
export interface UseChatReturn {
  messages: Message[];
  currentSession: ChatSession | null;
  loading: boolean;
  error: string | null;
  sendMessage: (content: string) => Promise<void>;
  startSession: (scenarioId: string) => Promise<void>;
  endSession: () => Promise<void>;
}

// ファイルアップロードフック
export interface UseFileUploadReturn {
  uploadFile: (file: File, sessionId: string) => Promise<string>;
  validateFile: (fileUrl: string, sessionId: string) => Promise<FileValidation>;
  getDownloadLink: (scenarioId: string) => Promise<DownloadLink>;
  loading: boolean;
  progress: number;
  error: string | null;
  // optional utilities
  uploadFileAndSendMessage?: (
    file: File,
    sessionId: string,
    onSendMessage: (content: string, type: 'file', fileUrl: string, fileName: string) => void
  ) => Promise<void>;
  uploadMultipleFiles?: (
    files: File[],
    sessionId: string,
    onProgress?: (fileIndex: number, progress: number) => void
  ) => Promise<string[]>;
  createFilePreviewUrl?: (file: File) => string;
  revokeFilePreviewUrl?: (url: string) => void;
  getFileInfo?: (file: File) => {
    name: string;
    size: number;
    type: string;
    lastModified: number;
    formattedSize: string;
    isValidType: boolean;
    isValidSize: boolean;
  };
  clearError?: () => void;
  clearProgress?: () => void;
}
