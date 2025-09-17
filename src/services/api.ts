import { auth } from './firebase';
import { APIResponse, APIError } from '../types/api';

// Cloud Functions 直叩き用ベースURL
// 優先順位: REACT_APP_API_BASE_URL > REACT_APP_FUNCTIONS_ORIGIN > 推測(us-central1-<project>)
const inferredProjectId = process.env.REACT_APP_FIREBASE_PROJECT_ID;
const inferredOrigin = inferredProjectId
  ? `https://us-central1-${inferredProjectId}.cloudfunctions.net`
  : '';
const API_BASE_URL = process.env.REACT_APP_API_BASE_URL
  || process.env.REACT_APP_FUNCTIONS_ORIGIN
  || inferredOrigin;

class ApiService {
  private async getAuthToken(): Promise<string> {
    const currentUser = auth.currentUser;
    if (!currentUser) {
      throw new Error('ユーザーが認証されていません');
    }
    return await currentUser.getIdToken();
  }

  private async makeRequest<T>(
    endpoint: string,
    options: RequestInit = {}
  ): Promise<APIResponse<T>> {
    try {
      const token = await this.getAuthToken();
      
      const config: RequestInit = {
        ...options,
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`,
          ...options.headers,
        },
      };

      const response = await fetch(`${API_BASE_URL}${endpoint}`, config);
      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.error?.message || `HTTP Error: ${response.status}`);
      }

      return data;
    } catch (error) {
      console.error('API Request Error:', error);
      throw error;
    }
  }

  // 認証関連
  async registerUser(userData: {
    uid: string;
    email: string;
    displayName: string;
    photoURL?: string;
  }): Promise<APIResponse> {
    return this.makeRequest('/api_auth_register', {
      method: 'POST',
      body: JSON.stringify(userData),
    });
  }

  // シナリオ関連
  async getScenarios(): Promise<APIResponse> {
    return this.makeRequest('/api_scenarios');
  }

  async getScenario(scenarioId: string): Promise<APIResponse> {
    return this.makeRequest(`/api_scenario_detail/${scenarioId}`);
  }

  // セッション関連
  async createSession(scenarioId: string): Promise<APIResponse> {
    return this.makeRequest('/api_sessions_create', {
      method: 'POST',
      body: JSON.stringify({ scenarioId }),
    });
  }

  async getSession(sessionId: string): Promise<APIResponse> {
    return this.makeRequest(`/api_sessions_get/${sessionId}`);
  }

  async completeSession(sessionId: string): Promise<APIResponse> {
    return this.makeRequest(`/api_sessions_complete/${sessionId}/complete`, {
      method: 'PUT',
    });
  }

  // チャット関連
  async sendMessage(messageData: {
    sessionId: string;
    content: string;
    type: 'text' | 'file';
    fileUrl?: string;
    fileName?: string;
  }): Promise<APIResponse> {
    return this.makeRequest('/api_chat_messages', {
      method: 'POST',
      body: JSON.stringify(messageData),
    });
  }

  async generateAiResponse(sessionId: string, userMessage: string): Promise<APIResponse> {
    return this.makeRequest('/api_chat_ai_response', {
      method: 'POST',
      body: JSON.stringify({
        sessionId,
        userMessage,
      }),
    });
  }

  // ファイル関連
  async uploadFile(file: File, sessionId: string): Promise<APIResponse> {
    try {
      const token = await this.getAuthToken();
      const formData = new FormData();
      formData.append('file', file);
      formData.append('sessionId', sessionId);

      const response = await fetch(`${API_BASE_URL}/api_files_upload`, {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${token}`,
        },
        body: formData,
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.error?.message || `Upload failed: ${response.status}`);
      }

      return data;
    } catch (error) {
      console.error('File Upload Error:', error);
      throw error;
    }
  }

  async validateFile(fileUrl: string, sessionId: string): Promise<APIResponse> {
    return this.makeRequest('/api_files_validate', {
      method: 'POST',
      body: JSON.stringify({
        fileUrl,
        sessionId,
      }),
    });
  }

  async getDownloadLink(scenarioId: string): Promise<APIResponse> {
    return this.makeRequest('/api_files_download_link', {
      method: 'POST',
      body: JSON.stringify({ scenarioId }),
    });
  }

  // ヘルスチェック
  async healthCheck(): Promise<APIResponse> {
    try {
      const response = await fetch(`${API_BASE_URL}/api_health`);
      return await response.json();
    } catch (error) {
      console.error('Health Check Error:', error);
      throw error;
    }
  }
}

// シングルトンインスタンス
export const apiService = new ApiService();
export default apiService;
