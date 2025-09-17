import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { apiService } from '../services/api';
import { Message, ChatSession } from '../types/chat';
import { UseChatReturn } from '../types/hooks';

// Fallback helpers to safely parse API responses without strict shapes
const getString = (v: any, fallback = ''): string =>
  typeof v === 'string' && v.length > 0 ? v : fallback;

const nowISO = () => new Date().toISOString();

export const useChat = (userId: string | null): UseChatReturn => {
  const [messages, setMessages] = useState<Message[]>([]);
  const [currentSession, setCurrentSession] = useState<ChatSession | null>(null);
  const [loading, setLoading] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);

  // Reset state when user changes (sign-in/out)
  useEffect(() => {
    setMessages([]);
    setCurrentSession(null);
    setError(null);
    setLoading(false);
  }, [userId]);

  const startSession = useCallback(async (scenarioId: string): Promise<void> => {
    if (!userId) {
      setError('ユーザーが認証されていません');
      return;
    }

    try {
      setLoading(true);
      setError(null);

      const res: any = await apiService.createSession(scenarioId);
      if (!res?.success) {
        throw new Error(res?.error?.message || 'セッションの作成に失敗しました');
      }

      const data = res.data ?? {};
      const sessionRaw = data.session ?? data;
      const sessionId = getString(sessionRaw.id || sessionRaw.sessionId);
      if (!sessionId) {
        throw new Error('セッションIDの取得に失敗しました');
      }

      const session: ChatSession = {
        id: sessionId,
        userId,
        scenarioId,
        status: (sessionRaw.status as ChatSession['status']) || 'started',
        startedAt: getString(sessionRaw.startedAt, nowISO()),
        completedAt: sessionRaw.completedAt ?? null,
        lastActivityAt: nowISO(),
        submittedFileUrl: sessionRaw.submittedFileUrl ?? null,
        feedback: sessionRaw.feedback ?? null,
        score: sessionRaw.score ?? null,
      };

      setCurrentSession(session);
      // Reset previous messages when starting a new session
      setMessages([]);
    } catch (e: any) {
      console.error('startSession error:', e);
      setError(e?.message || 'セッションの開始に失敗しました');
      throw e;
    } finally {
      setLoading(false);
    }
  }, [userId]);

  const sendMessage = useCallback(async (content: string): Promise<void> => {
    if (!currentSession) {
      setError('セッションが開始されていません');
      return;
    }

    const sessionId = currentSession.id;

    // Optimistically add the user message
    const userMessage: Message = {
      id: `${Date.now()}-user`,
      sessionId,
      sender: 'user',
      content,
      type: 'text',
      fileUrl: null,
      fileName: null,
      timestamp: nowISO(),
    };
    setMessages(prev => [...prev, userMessage]);

    try {
      setLoading(true);
      setError(null);

      await apiService.sendMessage({ sessionId, content, type: 'text' });

      // Ask backend to generate an AI response
      const aiRes: any = await apiService.generateAiResponse(sessionId, content);
      if (!aiRes?.success) {
        throw new Error(aiRes?.error?.message || 'AI応答の生成に失敗しました');
      }

      const data = aiRes.data ?? {};
      const aiMessage: Message = {
        id: getString(data.id, `${Date.now()}-ai`),
        sessionId,
        sender: 'ai',
        content: getString(data.content, '了解しました。次に進みましょう。'),
        type: (data.type as Message['type']) || 'text',
        fileUrl: data.fileUrl ?? null,
        fileName: data.fileName ?? null,
        timestamp: getString(data.timestamp, nowISO()),
      };

      setMessages(prev => [...prev, aiMessage]);
      setCurrentSession(s => (s ? { ...s, lastActivityAt: nowISO() } : s));
    } catch (e: any) {
      console.error('sendMessage error:', e);
      setError(e?.message || 'メッセージの送信に失敗しました');
      throw e;
    } finally {
      setLoading(false);
    }
  }, [currentSession]);

  const endSession = useCallback(async (): Promise<void> => {
    if (!currentSession) return;
    try {
      setLoading(true);
      setError(null);
      await apiService.completeSession(currentSession.id);
      setCurrentSession(s => (s ? { ...s, status: 'completed', completedAt: nowISO() } : s));
    } catch (e: any) {
      console.error('endSession error:', e);
      setError(e?.message || 'セッションの終了に失敗しました');
      throw e;
    } finally {
      setLoading(false);
    }
  }, [currentSession]);

  return {
    messages,
    currentSession,
    loading,
    error,
    sendMessage,
    startSession,
    endSession,
  };
};

export default useChat;

