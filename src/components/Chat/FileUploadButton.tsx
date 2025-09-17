import React, { useRef, useState } from 'react';
import { FileUploadButtonProps } from '../../types/components';
import './FileUploadButton.css';

const FileUploadButton: React.FC<FileUploadButtonProps> = ({ onFileSelect, disabled }) => {
  const inputRef = useRef<HTMLInputElement | null>(null);
  const [dragOver, setDragOver] = useState(false);
  const [selectedOnce, setSelectedOnce] = useState(false);

  const onClick = () => inputRef.current?.click();

  const onChange: React.ChangeEventHandler<HTMLInputElement> = (e) => {
    const file = e.target.files?.[0];
    if (file) {
      setSelectedOnce(true);
      onFileSelect(file);
      // Reset value to allow selecting the same file again
      e.currentTarget.value = '';
    }
  };

  const onDrop: React.DragEventHandler<HTMLDivElement> = (e) => {
    e.preventDefault();
    setDragOver(false);
    if (disabled) return;
    const file = e.dataTransfer.files?.[0];
    if (file) onFileSelect(file);
  };

  const onDragOver: React.DragEventHandler<HTMLDivElement> = (e) => {
    e.preventDefault();
    if (disabled) return;
    setDragOver(true);
  };

  const onDragLeave: React.DragEventHandler<HTMLDivElement> = () => setDragOver(false);

  return (
    <div
      className={`file-upload-button-container ${dragOver ? 'drag-over' : ''}`}
      onDrop={onDrop}
      onDragOver={onDragOver}
      onDragLeave={onDragLeave}
    >
      <button
        type="button"
        onClick={onClick}
        className={`file-upload-button ${selectedOnce ? 'file-selected' : ''}`}
        title={'ファイルをアップロード\n対応: .js .py .zip .txt .md .json .html .css'}
        disabled={disabled}
        aria-label="ファイルを選択"
      >
        <svg className="upload-icon" viewBox="0 0 24 24" width="20" height="20" fill="currentColor">
          <path d="M9 16h6v-6h4l-7-7-7 7h4zM5 18h14v2H5z" />
        </svg>
      </button>

      <input
        ref={inputRef}
        type="file"
        className="sr-only"
        onChange={onChange}
        accept=".js,.py,.zip,.txt,.md,.json,.html,.css"
        tabIndex={-1}
      />
    </div>
  );
};

export default FileUploadButton;

