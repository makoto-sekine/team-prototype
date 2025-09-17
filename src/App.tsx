import React, { useState, useEffect } from 'react';
import { useAuth } from './hooks/useAuth';
import { useChat } from './hooks/useChat';
import { useFileUpload } from './hooks/useFileUpload';
import SignIn from './components/Auth/SignIn';
import UserHeader from './components/Header/UserHeader';
import ScenarioSelect from './components/Sidebar/ScenarioSelect';
import ChatArea from './components/Chat/ChatArea';
import MessageInput from './components/Chat/MessageInput';
import { Scenario } from './types/scenario';
import { apiService } from './services/api';
import './App.css';

const App: React.FC = () => {
  const { user, loading: authLoading, error: authError, signIn, signOut } = useAuth();
  const { 
    messages, 
    currentSession, 
    loading: chatLoading, 
    error: chatError, 
    sendMessage, 
    startSession, 
    endSession 
  } = useChat(user?.uid || null);
  
  const { 
    uploadFile, 
    validateFile, 
    getDownloadLink,
    loading: fileLoading, 
    error: fileError 
  } = useFileUpload();

  const [scenarios, setScenarios] = useState<Scenario[]>([]);
  const [selectedScenario, setSelectedScenario] = useState<string | null>(null);
  const [scenarioDetail, setScenarioDetail] = useState<Scenario | null>(null);
  const [loading, setLoading] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);
  const [sidebarOpen, setSidebarOpen] = useState<boolean>(false);

  // シナリオ一覧の取得
  useEffect(() => {
    const fetchScenarios = async () => {
      if (!user) return;
      
      try {
        setLoading(true);
        const response = await apiService.getScenarios();
        
        if (response.success && response.data) {
          setScenarios(response.data);
        } else {
          setError('シナリオの取得に失敗しました');
        }
      } catch (error: any) {
        console.error('Failed to fetch scenarios:', error);
        setError(error.message || 'シナリオの取得中にエラーが発生しました');
      } finally {
        setLoading(false);
      }
    };

    fetchScenarios();
  }, [user]);

  // エラーのクリア
  const clearError = () => {
    setError(null);
  };

  // シナリオ選択
  const handleScenarioSelect = async (scenarioId: string) => {
    try {
      setError(null);
      
      // 既存のセッションを終了
      if (currentSession) {
        await endSession();
      }
      
      // 新しいセッションを開始
      await startSession(scenarioId);
      setSelectedScenario(scenarioId);
      // 詳細取得
      try {
        const detailRes: any = await apiService.getScenario(scenarioId);
        if (detailRes?.success && detailRes?.data) {
          setScenarioDetail(detailRes.data as Scenario);
        } else {
          setScenarioDetail(null);
        }
      } catch (e) {
        console.error('Failed to fetch scenario detail:', e);
        setScenarioDetail(null);
      }
      
      // モバイルではサイドバーを閉じる
      setSidebarOpen(false);
      
      console.log('Scenario selected:', scenarioId);
    } catch (error: any) {
      console.error('Failed to select scenario:', error);
      setError(error.message || 'シナリオの選択に失敗しました');
    }
  };

  // メッセージ送信
  const handleSendMessage = async (content: string) => {
    try {
      clearError();
      await sendMessage(content);
    } catch (error: any) {
      console.error('Failed to send message:', error);
      setError(error.message || 'メッセージの送信に失敗しました');
    }
  };

  // ファイルアップロード
  const handleFileUpload = async (file: File) => {
    if (!currentSession) {
      setError('セッションが開始されていません');
      return;
    }

    try {
      clearError();
      
      // ファイルをアップロード
      const fileUrl = await uploadFile(file, currentSession.id);
      
      // ファイルメッセージを送信
      await sendMessage(`ファイルをアップロードしました: ${file.name}`);
      
      // ファイル検証を実行（バックグラウンドで）
      setTimeout(async () => {
        try {
          await validateFile(fileUrl, currentSession.id);
        } catch (error) {
          console.error('File validation failed:', error);
        }
      }, 1000);
      
      console.log('File uploaded successfully:', file.name);
    } catch (error: any) {
      console.error('Failed to upload file:', error);
      setError(error.message || 'ファイルのアップロードに失敗しました');
    }
  };

  // サイドバーの開閉
  const toggleSidebar = () => {
    setSidebarOpen(!sidebarOpen);
  };

  // ローディング状態
  if (authLoading) {
    return (
      <div className="loading-container">
        <div className="loading-content">
          <div className="loading-spinner"></div>
          <p>読み込み中...</p>
        </div>
      </div>
    );
  }

  // 未認証状態
  if (!user) {
    return (
      <div className="app">
        {authError && (
          <div className="error-banner">
            <span>{authError}</span>
            <button onClick={() => window.location.reload()}>再読み込み</button>
          </div>
        )}
        <SignIn onSignIn={signIn} />
      </div>
    );
  }

  // 認証済み状態
  return (
    <div className="app">
      {/* エラーバナー */}
      {(error || chatError || fileError) && (
        <div className="error-banner">
          <span>{error || chatError || fileError}</span>
          <button onClick={clearError}>閉じる</button>
        </div>
      )}

      {/* ヘッダー */}
      <UserHeader user={user} onSignOut={signOut} />
      
      {/* メインコンテンツ */}
      <div className="app-content">
        {/* サイドバー */}
        <div className={`sidebar-container ${sidebarOpen ? 'open' : ''}`}>
          <ScenarioSelect
            scenarios={scenarios}
            selectedScenario={selectedScenario}
            onSelect={handleScenarioSelect}
          />
        </div>
        
        {/* チャットエリア */}
        <div className="chat-container">
          <ChatArea 
            messages={messages} 
            loading={chatLoading || fileLoading || loading} 
            scenario={scenarioDetail}
            getDownloadLink={getDownloadLink}
          />
          
          <MessageInput
            onSendMessage={handleSendMessage}
            onFileUpload={handleFileUpload}
            disabled={!currentSession || chatLoading || fileLoading}
          />
        </div>
        
        {/* モバイル用サイドバー開閉ボタン */}
        <button 
          className="sidebar-toggle"
          onClick={toggleSidebar}
          aria-label={sidebarOpen ? 'サイドバーを閉じる' : 'サイドバーを開く'}
        >
          <svg viewBox="0 0 24 24" width="24" height="24" fill="currentColor">
            {sidebarOpen ? (
              <path d="M19 6.41L17.59 5 12 10.59 6.41 5 5 6.41 10.59 12 5 17.59 6.41 19 12 13.41 17.59 19 19 17.59 13.41 12z"/>
            ) : (
              <path d="M3 18h18v-2H3v2zm0-5h18v-2H3v2zm0-7v2h18V6H3z"/>
            )}
          </svg>
        </button>
        
        {/* モバイル用オーバーレイ */}
        {sidebarOpen && (
          <div 
            className="sidebar-overlay"
            onClick={() => setSidebarOpen(false)}
            aria-hidden="true"
          />
        )}
      </div>
    </div>
  );
};

export default App;
