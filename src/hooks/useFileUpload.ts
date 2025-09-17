import { useState, useCallback } from 'react';
import { UseFileUploadReturn } from '../types/hooks';
import { FileValidation, DownloadLink } from '../types/file';
import { apiService } from '../services/api';
import { storageService } from '../services/storage';

export const useFileUpload = (): UseFileUploadReturn => {
  const [loading, setLoading] = useState<boolean>(false);
  const [progress, setProgress] = useState<number>(0);
  const [error, setError] = useState<string | null>(null);

  const clearError = useCallback(() => {
    setError(null);
  }, []);

  const clearProgress = useCallback(() => {
    setProgress(0);
  }, []);

  // ファイルアップロード
  const uploadFile = useCallback(async (file: File, sessionId: string): Promise<string> => {
    try {
      setLoading(true);
      setError(null);
      setProgress(0);

      // ファイル検証
      const validation = storageService.validateFile(file);
      if (!validation.valid) {
        throw new Error(validation.error);
      }

      console.log(`Uploading file: ${file.name} (${storageService.formatFileSize(file.size)})`);

      // APIサービスを使ってファイルをアップロード
      const response = await apiService.uploadFile(file, sessionId);

      if (!response.success || !response.data) {
        throw new Error(response.error?.message || 'ファイルのアップロードに失敗しました');
      }

      setProgress(100);
      console.log('File upload successful:', response.data.fileUrl);
      
      return response.data.fileUrl;

    } catch (error: any) {
      console.error('Upload error:', error);
      setError(error.message || 'ファイルのアップロードに失敗しました');
      throw error;
    } finally {
      setLoading(false);
    }
  }, []);

  // ファイル検証
  const validateFile = useCallback(async (fileUrl: string, sessionId: string): Promise<FileValidation> => {
    try {
      setLoading(true);
      setError(null);

      console.log('Validating file:', fileUrl);

      const response = await apiService.validateFile(fileUrl, sessionId);

      if (!response.success || !response.data) {
        throw new Error(response.error?.message || 'ファイルの検証に失敗しました');
      }

      const validation: FileValidation = {
        isValid: response.data.isValid,
        syntaxErrors: response.data.syntaxErrors || [],
        requirementChecks: response.data.requirementChecks || {},
        feedback: response.data.feedback || '',
      };

      console.log('File validation completed:', validation);
      return validation;

    } catch (error: any) {
      console.error('Validation error:', error);
      const errorMessage = error.message || 'ファイルの検証に失敗しました';
      setError(errorMessage);
      
      // エラー時のデフォルト検証結果
      return {
        isValid: false,
        syntaxErrors: [errorMessage],
        requirementChecks: {},
        feedback: 'ファイルの検証中にエラーが発生しました。',
      };
    } finally {
      setLoading(false);
    }
  }, []);

  // ダウンロードリンク取得
  const getDownloadLink = useCallback(async (scenarioId: string): Promise<DownloadLink> => {
    try {
      setLoading(true);
      setError(null);

      console.log('Getting download link for scenario:', scenarioId);

      const response = await apiService.getDownloadLink(scenarioId);

      if (!response.success || !response.data) {
        throw new Error(response.error?.message || 'ダウンロードリンクの取得に失敗しました');
      }

      const downloadLink: DownloadLink = {
        downloadUrl: response.data.downloadUrl,
        expiresAt: response.data.expiresAt,
        fileName: response.data.fileName,
      };

      console.log('Download link obtained:', downloadLink);
      return downloadLink;

    } catch (error: any) {
      console.error('Download link error:', error);
      const errorMessage = error.message || 'ダウンロードリンクの取得に失敗しました';
      setError(errorMessage);
      throw error;
    } finally {
      setLoading(false);
    }
  }, []);

  // ファイルアップロードとメッセージ送信を組み合わせた処理
  const uploadFileAndSendMessage = useCallback(async (
    file: File, 
    sessionId: string,
    onSendMessage: (content: string, type: 'file', fileUrl: string, fileName: string) => void
  ): Promise<void> => {
    try {
      // ファイルをアップロード
      const fileUrl = await uploadFile(file, sessionId);
      
      // ファイルメッセージを送信
      const messageContent = `ファイルをアップロードしました: ${file.name}`;
      onSendMessage(messageContent, 'file', fileUrl, file.name);

      // ファイル検証を実行（バックグラウンドで）
      setTimeout(async () => {
        try {
          await validateFile(fileUrl, sessionId);
        } catch (error) {
          console.error('Background validation failed:', error);
        }
      }, 1000);

    } catch (error) {
      console.error('Upload and send message failed:', error);
      throw error;
    }
  }, [uploadFile, validateFile]);

  // 複数ファイルの一括アップロード（将来の拡張用）
  const uploadMultipleFiles = useCallback(async (
    files: File[], 
    sessionId: string,
    onProgress?: (fileIndex: number, progress: number) => void
  ): Promise<string[]> => {
    const results: string[] = [];
    
    for (let i = 0; i < files.length; i++) {
      try {
        const fileUrl = await uploadFile(files[i], sessionId);
        results.push(fileUrl);
        
        if (onProgress) {
          onProgress(i, 100);
        }
      } catch (error) {
        console.error(`Failed to upload file ${i}:`, error);
        throw error;
      }
    }
    
    return results;
  }, [uploadFile]);

  // ローカルファイルのプレビュー用URL生成
  const createFilePreviewUrl = useCallback((file: File): string => {
    return URL.createObjectURL(file);
  }, []);

  // プレビューURLのクリーンアップ
  const revokeFilePreviewUrl = useCallback((url: string): void => {
    URL.revokeObjectURL(url);
  }, []);

  // ファイル情報の取得
  const getFileInfo = useCallback((file: File) => {
    return {
      name: file.name,
      size: file.size,
      type: file.type,
      lastModified: file.lastModified,
      formattedSize: storageService.formatFileSize(file.size),
      isValidType: storageService.validateFileType(file, ['.js', '.py', '.zip', '.txt', '.md', '.json', '.html', '.css']),
      isValidSize: storageService.validateFileSize(file, 10 * 1024 * 1024), // 10MB
    };
  }, []);

  return {
    uploadFile,
    validateFile,
    getDownloadLink,
    loading,
    progress,
    error,
    // 追加のユーティリティ関数
    uploadFileAndSendMessage,
    uploadMultipleFiles,
    createFilePreviewUrl,
    revokeFilePreviewUrl,
    getFileInfo,
    clearError,
    clearProgress,
  };
};