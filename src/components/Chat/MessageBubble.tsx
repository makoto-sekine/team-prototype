import React from 'react';
import { MessageBubbleProps } from '../../types/components';
import FileMessage from './FileMessage';
import './MessageBubble.css';

const MessageBubble: React.FC<MessageBubbleProps> = ({ message }) => {
  const isUser = message.sender === 'user';
  
  // タイムスタンプのフォーマット
  const formatTime = (timestamp: string): string => {
    try {
      const date = new Date(timestamp);
      return date.toLocaleTimeString('ja-JP', {
        hour: '2-digit',
        minute: '2-digit',
      });
    } catch {
      return '';
    }
  };

  // メッセージ内容の改行を処理
  const formatMessageContent = (content: string): JSX.Element[] => {
    return content.split('\n').map((line, index) => (
      <React.Fragment key={index}>
        {line}
        {index < content.split('\n').length - 1 && <br />}
      </React.Fragment>
    ));
  };

  return (
    <div className={`message-bubble-container ${isUser ? 'user' : 'ai'}`}>
      <div className="message-bubble">
        <div className="message-header">
          <div className="sender-info">
            {!isUser && (
              <div className="ai-avatar">
                <svg viewBox="0 0 24 24" width="16" height="16" fill="currentColor">
                  <path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm-2 15l-5-5 1.41-1.41L10 14.17l7.59-7.59L19 8l-9 9z"/>
                </svg>
              </div>
            )}
            <span className="sender-name">
              {isUser ? 'あなた' : 'AI (PM)'}
            </span>
          </div>
          
          <span className="message-timestamp">
            {formatTime(message.timestamp)}
          </span>
        </div>
        
        <div className="message-content">
          {message.type === 'file' ? (
            <FileMessage 
              fileName={message.fileName || 'ファイル'} 
              fileUrl={message.fileUrl || ''} 
            />
          ) : message.type === 'download_link' ? (
            <div className="download-link-message">
              <div className="download-icon">📎</div>
              <div className="download-content">
                <div className="download-text">
                  {formatMessageContent(message.content)}
                </div>
                {message.fileUrl && (
                  <a 
                    href={message.fileUrl}
                    download={message.fileName}
                    className="download-button"
                    target="_blank"
                    rel="noopener noreferrer"
                  >
                    <svg viewBox="0 0 24 24" width="16" height="16" fill="currentColor">
                      <path d="M19 9h-4V3H9v6H5l7 7 7-7zM5 18v2h14v-2H5z"/>
                    </svg>
                    ダウンロード
                  </a>
                )}
              </div>
            </div>
          ) : (
            <div className="text-message">
              {formatMessageContent(message.content)}
            </div>
          )}
        </div>
        
        {/* メッセージの状態インジケーター */}
        {isUser && (
          <div className="message-status">
            <svg viewBox="0 0 24 24" width="12" height="12" fill="currentColor">
              <path d="M9 16.17L4.83 12l-1.42 1.41L9 19 21 7l-1.41-1.41z"/>
            </svg>
          </div>
        )}
      </div>
    </div>
  );
};

export default MessageBubble;