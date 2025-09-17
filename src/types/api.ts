export interface APIResponse<T = any> {
  success: boolean;
  data?: T;
  error?: {
    code: string;
    message: string;
  };
  timestamp: string;
}

export interface APIError {
  code: string;
  message: string;
  details?: any;
}

export interface CreateSessionRequest {
  scenarioId: string;
}

export interface SendMessageRequest {
  sessionId: string;
  content: string;
  type: 'text' | 'file';
  fileUrl?: string;
  fileName?: string;
}

export interface FileUploadRequest {
  file: File;
  sessionId: string;
}

export interface FileValidationRequest {
  fileUrl: string;
  sessionId: string;
}

export interface DownloadLinkRequest {
  scenarioId: string;
}