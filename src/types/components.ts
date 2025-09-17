import { User } from './user';
import { Scenario } from './scenario';
import { Message } from './chat';

// 認証関連コンポーネント
export interface SignInProps {
  onSignIn: () => void | Promise<void>;
}

// ヘッダー・ナビゲーション
export interface UserHeaderProps {
  user: User;
  onSignOut: () => void;
}

export interface ScenarioSelectProps {
  scenarios: Scenario[];
  selectedScenario: string | null;
  onSelect: (scenarioId: string) => void;
}

// チャット関連コンポーネント
export interface ChatAreaProps {
  messages: Message[];
  loading: boolean;
  scenario?: import('./scenario').Scenario | null;
  getDownloadLink?: (scenarioId: string) => Promise<import('./file').DownloadLink>;
}

export interface MessageBubbleProps {
  message: Message;
}

export interface MessageInputProps {
  onSendMessage: (message: string) => void;
  onFileUpload: (file: File) => void;
  disabled: boolean;
}

export interface FileUploadButtonProps {
  onFileSelect: (file: File) => void;
  disabled: boolean;
}

export interface FileMessageProps {
  fileName: string;
  fileUrl: string;
}

// エラー・ローディング
export interface LoadingMessageProps {
  message?: string;
}

export interface ErrorMessageProps {
  error: string;
  onRetry?: () => void;
}

export interface UploadProgressProps {
  progress: number;
  fileName: string;
}
