import { useState, useEffect, useCallback } from 'react';
import { User as FirebaseUser, signInWithPopup, signOut as firebaseSignOut } from 'firebase/auth';
import { auth, googleProvider } from '../services/firebase';
import { User } from '../types/user';
import { UseAuthReturn } from '../types/hooks';
import { apiService } from '../services/api';

export const useAuth = (): UseAuthReturn => {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);

  // Firebase UserをアプリのUser型に変換
  const convertFirebaseUser = (firebaseUser: FirebaseUser): User => {
    return {
      uid: firebaseUser.uid,
      email: firebaseUser.email || '',
      displayName: firebaseUser.displayName || '',
      photoURL: firebaseUser.photoURL,
      createdAt: firebaseUser.metadata.creationTime || new Date().toISOString(),
      lastLoginAt: firebaseUser.metadata.lastSignInTime || new Date().toISOString(),
      currentScenario: null
    };
  };

  // ユーザー登録/更新
  const registerOrUpdateUser = async (firebaseUser: FirebaseUser): Promise<void> => {
    try {
      const userData = {
        uid: firebaseUser.uid,
        email: firebaseUser.email || '',
        displayName: firebaseUser.displayName || '',
        photoURL: firebaseUser.photoURL || undefined,
      };

      await apiService.registerUser(userData);
    } catch (error) {
      console.error('User registration failed:', error);
      // 登録が失敗してもサインインは継続
    }
  };

  // サインイン処理
  const signIn = useCallback(async (): Promise<void> => {
    try {
      setLoading(true);
      setError(null);

      const result = await signInWithPopup(auth, googleProvider);
      const firebaseUser = result.user;

      // バックエンドにユーザー情報を登録/更新
      await registerOrUpdateUser(firebaseUser);

      const appUser = convertFirebaseUser(firebaseUser);
      setUser(appUser);

      console.log('Sign in successful:', appUser);
    } catch (error: any) {
      console.error('Sign in error:', error);
      
      let errorMessage = 'サインインに失敗しました';
      if (error.code === 'auth/popup-closed-by-user') {
        errorMessage = 'サインインがキャンセルされました';
      } else if (error.code === 'auth/popup-blocked') {
        errorMessage = 'ポップアップがブロックされました。ブラウザの設定を確認してください';
      }
      
      setError(errorMessage);
    } finally {
      setLoading(false);
    }
  }, []);

  // サインアウト処理
  const signOut = useCallback(async (): Promise<void> => {
    try {
      setLoading(true);
      setError(null);

      await firebaseSignOut(auth);
      setUser(null);

      console.log('Sign out successful');
    } catch (error: any) {
      console.error('Sign out error:', error);
      setError('サインアウトに失敗しました');
    } finally {
      setLoading(false);
    }
  }, []);

  // 認証状態の監視
  useEffect(() => {
    const unsubscribe = auth.onAuthStateChanged(async (firebaseUser) => {
      try {
        setLoading(true);
        setError(null);

        if (firebaseUser) {
          // ユーザーがサインインしている場合
          // バックエンド登録は非同期で行い、UI の表示をブロックしない
          registerOrUpdateUser(firebaseUser).catch((e) => {
            console.warn('User registration (background) failed:', e);
          });
          const appUser = convertFirebaseUser(firebaseUser);
          setUser(appUser);
        } else {
          // ユーザーがサインアウトしている場合
          setUser(null);
        }
      } catch (error: any) {
        console.error('Auth state change error:', error);
        setError('認証状態の確認に失敗しました');
      } finally {
        setLoading(false);
      }
    });

    return unsubscribe;
  }, []);

  // トークンの更新監視（オプション）
  useEffect(() => {
    if (!user) return;

    const interval = setInterval(async () => {
      try {
        const currentUser = auth.currentUser;
        if (currentUser) {
          // トークンを更新（必要に応じて）
          await currentUser.getIdToken(true);
        }
      } catch (error) {
        console.error('Token refresh error:', error);
      }
    }, 55 * 60 * 1000); // 55分ごとにリフレッシュ

    return () => clearInterval(interval);
  }, [user]);

  return {
    user,
    loading,
    error,
    signIn,
    signOut
  };
};
