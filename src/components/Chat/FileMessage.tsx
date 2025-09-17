import React from 'react';
import { FileMessageProps } from '../../types/components';
import './FileMessage.css';

const FileMessage: React.FC<FileMessageProps> = ({ fileName, fileUrl }) => {
  // ファイル拡張子からアイコンを決定
  const getFileIcon = (fileName: string): string => {
    const extension = fileName.toLowerCase().split('.').pop();
    
    switch (extension) {
      case 'js':
      case 'jsx':
        return '📄'; // JavaScript
      case 'py':
        return '🐍'; // Python
      case 'zip':
      case 'rar':
        return '🗜️'; // Archive
      case 'txt':
        return '📝'; // Text
      case 'md':
        return '📋'; // Markdown
      case 'json':
        return '⚙️'; // JSON
      case 'html':
      case 'htm':
        return '🌐'; // HTML
      case 'css':
        return '🎨'; // CSS
      case 'pdf':
        return '📕'; // PDF
      case 'doc':
      case 'docx':
        return '📘'; // Word
      case 'xls':
      case 'xlsx':
        return '📊'; // Excel
      case 'png':
      case 'jpg':
      case 'jpeg':
      case 'gif':
      case 'svg':
        return '🖼️'; // Image
      default:
        return '📄'; // Default file
    }
  };

  // ファイルサイズを取得（可能な場合）
  const getFileSizeFromUrl = async (url: string): Promise<string | null> => {
    try {
      const response = await fetch(url, { method: 'HEAD' });
      const contentLength = response.headers.get('content-length');
      if (contentLength) {
        const bytes = parseInt(contentLength);
        return formatFileSize(bytes);
      }
    } catch {
      // エラーは無視
    }
    return null;
  };

  // ファイルサイズの人間が読みやすい形式への変換
  const formatFileSize = (bytes: number): string => {
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    if (bytes === 0) return '0 Bytes';
    const i = Math.floor(Math.log(bytes) / Math.log(1024));
    return Math.round(bytes / Math.pow(1024, i) * 100) / 100 + ' ' + sizes[i];
  };

  // ダウンロードハンドラー
  const handleDownload = () => {
    if (!fileUrl) return;
    
    // 新しいタブでファイルを開く（ダウンロード）
    const link = document.createElement('a');
    link.href = fileUrl;
    link.download = fileName;
    link.target = '_blank';
    link.rel = 'noopener noreferrer';
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  };

  // ファイルプレビュー（可能な場合）
  const canPreview = (fileName: string): boolean => {
    const extension = fileName.toLowerCase().split('.').pop();
    return ['txt', 'md', 'json', 'html', 'css', 'js', 'py'].includes(extension || '');
  };

  const [fileSize, setFileSize] = React.useState<string | null>(null);

  React.useEffect(() => {
    if (fileUrl) {
      getFileSizeFromUrl(fileUrl).then(setFileSize);
    }
  }, [fileUrl]);

  return (
    <div className="file-message">
      <div className="file-icon">
        {getFileIcon(fileName)}
      </div>
      
      <div className="file-info">
        <div className="file-name" title={fileName}>
          {fileName}
        </div>
        
        {fileSize && (
          <div className="file-size">
            {fileSize}
          </div>
        )}
        
        <div className="file-actions">
          {fileUrl && (
            <>
              <button
                className="file-action-button download-button"
                onClick={handleDownload}
                title="ファイルをダウンロード"
              >
                <svg viewBox="0 0 24 24" width="16" height="16" fill="currentColor">
                  <path d="M19 9h-4V3H9v6H5l7 7 7-7zM5 18v2h14v-2H5z"/>
                </svg>
                ダウンロード
              </button>
              
              {canPreview(fileName) && (
                <a
                  href={fileUrl}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="file-action-button preview-button"
                  title="ファイルをプレビュー"
                >
                  <svg viewBox="0 0 24 24" width="16" height="16" fill="currentColor">
                    <path d="M12 4.5C7 4.5 2.73 7.61 1 12c1.73 4.39 6 7.5 11 7.5s9.27-3.11 11-7.5c-1.73-4.39-6-7.5-11-7.5zM12 17c-2.76 0-5-2.24-5-5s2.24-5 5-5 5 2.24 5 5-2.24 5-5 5zm0-8c-1.66 0-3 1.34-3 3s1.34 3 3 3 3-1.34 3-3-1.34-3-3-3z"/>
                  </svg>
                  プレビュー
                </a>
              )}
            </>
          )}
        </div>
      </div>
    </div>
  );
};

export default FileMessage;