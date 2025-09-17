import { storage, auth } from './firebase';
import { ref, uploadBytesResumable, getDownloadURL, UploadTaskSnapshot } from 'firebase/storage';

export interface UploadProgress {
  bytesTransferred: number;
  totalBytes: number;
  percentage: number;
}

export interface UploadResult {
  downloadURL: string;
  path: string;
  size: number;
}

class StorageService {
  /**
   * ファイルをCloud Storageにアップロード
   */
  async uploadFile(
    file: File,
    path: string,
    onProgress?: (progress: UploadProgress) => void
  ): Promise<UploadResult> {
    return new Promise((resolve, reject) => {
      try {
        // 認証確認
        const currentUser = auth.currentUser;
        if (!currentUser) {
          reject(new Error('ユーザーが認証されていません'));
          return;
        }

        // ストレージ参照を作成
        const storageRef = ref(storage, path);
        const uploadTask = uploadBytesResumable(storageRef, file);

        uploadTask.on(
          'state_changed',
          (snapshot: UploadTaskSnapshot) => {
            // アップロード進捗
            const progress: UploadProgress = {
              bytesTransferred: snapshot.bytesTransferred,
              totalBytes: snapshot.totalBytes,
              percentage: (snapshot.bytesTransferred / snapshot.totalBytes) * 100,
            };

            if (onProgress) {
              onProgress(progress);
            }
          },
          (error) => {
            // エラーハンドリング
            console.error('Upload error:', error);
            reject(error);
          },
          async () => {
            // アップロード完了
            try {
              const downloadURL = await getDownloadURL(uploadTask.snapshot.ref);
              const result: UploadResult = {
                downloadURL,
                path: uploadTask.snapshot.ref.fullPath,
                size: uploadTask.snapshot.totalBytes,
              };
              resolve(result);
            } catch (error) {
              reject(error);
            }
          }
        );
      } catch (error) {
        reject(error);
      }
    });
  }

  /**
   * ユーザーの提出ファイルをアップロード
   */
  async uploadSubmissionFile(
    file: File,
    sessionId: string,
    onProgress?: (progress: UploadProgress) => void
  ): Promise<UploadResult> {
    const currentUser = auth.currentUser;
    if (!currentUser) {
      throw new Error('ユーザーが認証されていません');
    }

    const timestamp = new Date().toISOString().replace(/[:.]/g, '-');
    const fileName = `${timestamp}_${file.name}`;
    const path = `uploads/${currentUser.uid}/${sessionId}/${fileName}`;

    return this.uploadFile(file, path, onProgress);
  }

  /**
   * 一時ファイルをアップロード
   */
  async uploadTempFile(
    file: File,
    onProgress?: (progress: UploadProgress) => void
  ): Promise<UploadResult> {
    const currentUser = auth.currentUser;
    if (!currentUser) {
      throw new Error('ユーザーが認証されていません');
    }

    const timestamp = new Date().toISOString().replace(/[:.]/g, '-');
    const fileName = `${timestamp}_${file.name}`;
    const path = `temp/${currentUser.uid}/${fileName}`;

    return this.uploadFile(file, path, onProgress);
  }

  /**
   * ファイル形式の検証
   */
  validateFileType(file: File, allowedTypes: string[]): boolean {
    const fileExtension = file.name.toLowerCase().split('.').pop();
    return allowedTypes.some(type => 
      type.startsWith('.') 
        ? type.substring(1) === fileExtension
        : file.type.includes(type)
    );
  }

  /**
   * ファイルサイズの検証
   */
  validateFileSize(file: File, maxSizeBytes: number): boolean {
    return file.size <= maxSizeBytes;
  }

  /**
   * ファイルの総合的な検証
   */
  validateFile(file: File): { valid: boolean; error?: string } {
    const allowedTypes = ['.js', '.py', '.zip', '.txt', '.md', '.json', '.html', '.css'];
    const maxSizeBytes = 10 * 1024 * 1024; // 10MB

    if (!file) {
      return { valid: false, error: 'ファイルが選択されていません' };
    }

    if (!this.validateFileType(file, allowedTypes)) {
      return {
        valid: false,
        error: `許可されていないファイル形式です。許可形式: ${allowedTypes.join(', ')}`
      };
    }

    if (!this.validateFileSize(file, maxSizeBytes)) {
      return {
        valid: false,
        error: `ファイルサイズが大きすぎます。最大サイズ: ${maxSizeBytes / (1024 * 1024)}MB`
      };
    }

    return { valid: true };
  }

  /**
   * ファイルサイズを人間が読みやすい形式に変換
   */
  formatFileSize(bytes: number): string {
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    if (bytes === 0) return '0 Bytes';
    const i = Math.floor(Math.log(bytes) / Math.log(1024));
    return Math.round(bytes / Math.pow(1024, i) * 100) / 100 + ' ' + sizes[i];
  }

  /**
   * MIME typeからファイル拡張子を取得
   */
  getFileExtensionFromMimeType(mimeType: string): string {
    const mimeTypes: { [key: string]: string } = {
      'text/javascript': '.js',
      'application/javascript': '.js',
      'text/x-python': '.py',
      'application/x-python-code': '.py',
      'application/zip': '.zip',
      'text/plain': '.txt',
      'text/markdown': '.md',
      'application/json': '.json',
      'text/html': '.html',
      'text/css': '.css',
    };

    return mimeTypes[mimeType] || '';
  }
}

// シングルトンインスタンス
export const storageService = new StorageService();
export default storageService;