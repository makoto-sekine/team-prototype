export interface FileUpload {
  file: File;
  progress: number;
  status: 'pending' | 'uploading' | 'completed' | 'error';
  error?: string;
}

export interface FileValidation {
  isValid: boolean;
  syntaxErrors: string[];
  requirementChecks: Record<string, boolean>;
  feedback: string;
}

export interface DownloadLink {
  downloadUrl: string;
  expiresAt: string;
  fileName: string;
}