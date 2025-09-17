import React, { useEffect, useRef, useState } from 'react';
import { ChatAreaProps } from '../../types/components';
import MessageBubble from './MessageBubble';
import './ChatArea.css';
import './LoadingMessage.css';

const ChatArea: React.FC<ChatAreaProps> = ({ messages, loading, scenario, getDownloadLink }) => {
  const containerRef = useRef<HTMLDivElement | null>(null);
  const endRef = useRef<HTMLDivElement | null>(null);
  const [showScrollButton, setShowScrollButton] = useState(false);
  const [downloading, setDownloading] = useState(false);

  // Auto scroll to bottom on new messages
  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages.length]);

  // Track scroll position
  useEffect(() => {
    const el = containerRef.current;
    if (!el) return;
    const onScroll = () => {
      const nearBottom = el.scrollHeight - el.scrollTop - el.clientHeight < 100;
      setShowScrollButton(!nearBottom);
    };
    el.addEventListener('scroll', onScroll);
    onScroll();
    return () => el.removeEventListener('scroll', onScroll);
  }, []);

  const scrollToBottom = () => {
    endRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  const hasMessages = messages && messages.length > 0;
  const hasScenario = !!scenario;

  const handleDownload = async () => {
    if (!scenario || !getDownloadLink) return;
    try {
      setDownloading(true);
      const link = await getDownloadLink(scenario.id);
      if (link?.downloadUrl) {
        window.open(link.downloadUrl, '_blank', 'noopener');
      }
    } catch (e) {
      console.error('Failed to get download link:', e);
    } finally {
      setDownloading(false);
    }
  };

  return (
    <div className="chat-area">
      <div className="chat-container">
        <div className="messages-container" ref={containerRef}>
          {!hasMessages && !loading && !hasScenario && (
            <div className="welcome-message">
              <div className="welcome-content">
                <div className="welcome-icon">💬</div>
                <h2 className="welcome-title">ようこそ！</h2>
                <p className="welcome-text">左のシナリオを選択して、AIとのチャットを開始しましょう。</p>
              </div>
            </div>
          )}

          {hasScenario && (
            <div className="scenario-card" role="region" aria-label="シナリオ情報">
              <div className="scenario-header">
                <h2 className="scenario-title">{scenario?.title}</h2>
                <span className={`scenario-badge diff-${scenario?.difficulty}`}>{
                  scenario?.difficulty === 'beginner' ? '初級' : scenario?.difficulty === 'intermediate' ? '中級' : '上級'
                }</span>
              </div>
              <p className="scenario-description">{scenario?.description}</p>
              {scenario?.requirements?.length ? (
                <div className="scenario-section">
                  <h3 className="scenario-section-title">要件</h3>
                  <ul className="scenario-list">
                    {scenario.requirements.map((r, idx) => (
                      <li key={idx}>{r}</li>
                    ))}
                  </ul>
                </div>
              ) : null}
              {scenario?.checkPoints?.length ? (
                <div className="scenario-section">
                  <h3 className="scenario-section-title">チェックポイント</h3>
                  <ul className="scenario-list">
                    {scenario.checkPoints.map((c, idx) => (
                      <li key={idx}>{c}</li>
                    ))}
                  </ul>
                </div>
              ) : null}
              <div className="scenario-actions">
                {scenario?.downloadFileUrl ? (
                  <a className="scenario-download" href={scenario.downloadFileUrl} target="_blank" rel="noopener noreferrer">
                    課題ファイルを開く
                  </a>
                ) : getDownloadLink ? (
                  <button className="scenario-download" onClick={handleDownload} disabled={downloading}>
                    {downloading ? '生成中...' : '課題ファイルのダウンロードリンクを取得'}
                  </button>
                ) : null}
              </div>
            </div>
          )}

          {messages.map((m) => (
            <MessageBubble key={m.id} message={m} />
          ))}

          {loading && (
            <div className="loading-message-container">
              <div className="loading-message">
                <div className="loading-header">
                  <div className="sender-info">
                    <div className="ai-avatar loading">
                      <svg viewBox="0 0 24 24" width="12" height="12" fill="currentColor">
                        <path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2z"/>
                      </svg>
                    </div>
                    <span className="sender-name">AI (PM)</span>
                  </div>
                </div>
                <div className="loading-content">
                  <div className="loading-dots-container">
                    <div className="loading-dots" aria-label="AIが応答を生成中">
                      <div className="loading-dot" />
                      <div className="loading-dot" />
                      <div className="loading-dot" />
                    </div>
                  </div>
                  <div className="loading-text">応答を生成しています...</div>
                </div>
              </div>
            </div>
          )}

          <div className="messages-end" ref={endRef} />
        </div>

        {showScrollButton && (
          <button className="scroll-to-bottom" onClick={scrollToBottom} aria-label="下までスクロール">
            <svg viewBox="0 0 24 24" width="20" height="20" fill="currentColor">
              <path d="M7 10l5 5 5-5z" />
            </svg>
          </button>
        )}
      </div>
    </div>
  );
};

export default ChatArea;
