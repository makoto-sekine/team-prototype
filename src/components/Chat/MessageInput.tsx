import React, { useCallback, useEffect, useRef, useState } from 'react';
import { MessageInputProps } from '../../types/components';
import FileUploadButton from './FileUploadButton';
import './MessageInput.css';

const MAX_LENGTH = 2000;

const MessageInput: React.FC<MessageInputProps> = ({ onSendMessage, onFileUpload, disabled }) => {
  const [value, setValue] = useState('');
  const textareaRef = useRef<HTMLTextAreaElement | null>(null);

  useEffect(() => {
    // Auto-resize textarea
    const el = textareaRef.current;
    if (!el) return;
    el.style.height = 'auto';
    el.style.height = `${Math.min(el.scrollHeight, 120)}px`;
  }, [value]);

  const send = useCallback(() => {
    const content = value.trim();
    if (!content || disabled) return;
    onSendMessage(content);
    setValue('');
  }, [value, disabled, onSendMessage]);

  const onKeyDown: React.KeyboardEventHandler<HTMLTextAreaElement> = (e) => {
    if ((e.key === 'Enter' && (e.metaKey || e.ctrlKey)) || (e.key === 'Enter' && !e.shiftKey)) {
      e.preventDefault();
      send();
    }
  };

  const onChange: React.ChangeEventHandler<HTMLTextAreaElement> = (e) => {
    const next = e.target.value.slice(0, MAX_LENGTH);
    setValue(next);
  };

  const onFileSelect = (file: File) => {
    if (disabled) return;
    onFileUpload(file);
  };

  return (
    <div className="message-input-container">
      <div className="input-area">
        <div className="input-wrapper">
          <textarea
            ref={textareaRef}
            className="message-textarea"
            placeholder={disabled ? 'シナリオを開始してください' : 'メッセージを入力...（Enterで送信 / Shift+Enterで改行）'}
            value={value}
            onChange={onChange}
            onKeyDown={onKeyDown}
            disabled={disabled}
            rows={1}
          />
          <div className="character-count">{value.length}/{MAX_LENGTH}</div>
        </div>

        <div className="input-actions">
          <FileUploadButton onFileSelect={onFileSelect} disabled={disabled} />
          <button
            type="button"
            className="send-button"
            onClick={send}
            disabled={disabled || value.trim().length === 0}
            aria-label="送信"
          >
            <svg className="send-icon" viewBox="0 0 24 24" width="20" height="20" fill="currentColor">
              <path d="M2 21l21-9L2 3v7l15 2-15 2v7z" />
            </svg>
          </button>
        </div>
      </div>

      <div className="input-hint" aria-hidden="true">
        <span className="hint-text">Enterで送信</span>
        <span className="hint-separator">•</span>
        <span className="hint-text">Shift+Enterで改行</span>
        <span className="hint-separator">•</span>
        <span className="hint-text">ファイル添付に対応</span>
      </div>
    </div>
  );
};

export default MessageInput;

