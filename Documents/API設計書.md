# API設計書（Cloud Functions 直アクセス版）

## 1. API概要

### 1.1 基本情報
- プラットフォーム: Cloud Functions for Firebase (Python 3.11)
- 認証方式: Firebase ID Token
- データ形式: JSON
- ベースURL: `https://[region]-[project-id].cloudfunctions.net`

注: Firebase Hosting のリライトは使用せず、各関数エンドポイントへ直接アクセスします。

### 1.2 共通仕様
- **認証ヘッダー**: `Authorization: Bearer [Firebase ID Token]`
- **Content-Type**: `application/json`
- **タイムゾーン**: UTC
- **レート制限**: 100 requests/minute/user

### 1.3 共通レスポンス形式
```javascript
// 成功レスポンス
{
  success: true,
  data: any,
  timestamp: string // ISO 8601
}

// エラーレスポンス
{
  success: false,
  error: {
    code: string,
    message: string
  },
  timestamp: string // ISO 8601
}
```

## 2. 認証API

### 2.1 ユーザー登録・更新
エンドポイント（関数名）:
```
POST /api_auth_register
```

**リクエストボディ**:
```javascript
{
  uid: string,        // Firebase Auth UID
  email: string,      // メールアドレス
  displayName: string, // 表示名
  photoURL: string    // プロフィール画像URL
}
```

**レスポンス**:
```javascript
{
  success: true,
  data: {
    uid: string,
    email: string,
    displayName: string,
    photoURL: string,
    createdAt: string,
    lastLoginAt: string
  }
}
```

**エラーコード**:
- `AUTH_INVALID_TOKEN`: 無効なID Token
- `USER_CREATION_FAILED`: ユーザー作成失敗

## 3. シナリオAPI

### 3.1 シナリオ一覧取得
エンドポイント:
```
GET /api_scenarios
```

**レスポンス**:
```javascript
{
  success: true,
  data: [
    {
      id: string,
      title: string,
      description: string,
      difficulty: string,
      isActive: boolean
    }
  ]
}
```

### 3.2 シナリオ詳細取得
エンドポイント:
```
GET /api_scenario_detail/:scenarioId
```

**レスポンス**:
```javascript
{
  success: true,
  data: {
    id: string,
    title: string,
    description: string,
    difficulty: string,
    downloadFileUrl: string,
    requirements: string[],
    checkPoints: string[]
  }
}
```

**エラーコード**:
- `SCENARIO_NOT_FOUND`: シナリオが見つからない

## 4. セッションAPI

### 4.1 セッション開始
エンドポイント:
```
POST /api_sessions_create
```

**リクエストボディ**:
```javascript
{
  scenarioId: string
}
```

**レスポンス**:
```javascript
{
  success: true,
  data: {
    sessionId: string,
    userId: string,
    scenarioId: string,
    status: "started",
    startedAt: string
  }
}
```

**エラーコード**:
- `ACTIVE_SESSION_EXISTS`: アクティブなセッションが既に存在
- `SCENARIO_NOT_FOUND`: シナリオが見つからない

### 4.2 セッション情報取得
エンドポイント:
```
GET /api_sessions_get/:sessionId
```

**レスポンス**:
```javascript
{
  success: true,
  data: {
    id: string,
    userId: string,
    scenarioId: string,
    status: string,
    startedAt: string,
    completedAt: string | null,
    feedback: string | null,
    score: number | null
  }
}
```

### 4.3 セッション完了
エンドポイント:
```
PUT /api_sessions_complete/:sessionId/complete
```

**レスポンス**:
```javascript
{
  success: true,
  data: {
    sessionId: string,
    status: "completed",
    completedAt: string,
    finalScore: number
  }
}
```

## 5. チャットAPI

### 5.1 メッセージ送信
エンドポイント:
```
POST /api_chat_messages
```

**リクエストボディ**:
```javascript
{
  sessionId: string,
  content: string,
  type: "text" | "file",
  fileUrl?: string,
  fileName?: string
}
```

**レスポンス**:
```javascript
{
  success: true,
  data: {
    messageId: string,
    sessionId: string,
    sender: "user",
    content: string,
    type: string,
    timestamp: string
  }
}
```

### 5.2 AI応答生成
エンドポイント:
```
POST /api_chat_ai_response
```

**リクエストボディ**:
```javascript
{
  sessionId: string,
  userMessage: string
}
```

**レスポンス**:
```javascript
{
  success: true,
  data: {
    messageId: string,
    sessionId: string,
    sender: "ai",
    content: string,
    type: "text",
    timestamp: string
  }
}
```

**エラーコード**:
- `AI_SERVICE_ERROR`: AI サービスエラー
- `SESSION_NOT_FOUND`: セッションが見つからない

## 6. ファイルAPI

### 6.1 ファイルアップロード
エンドポイント:
```
POST /api_files_upload
```

**リクエスト**: multipart/form-data
- `file`: アップロードファイル (最大10MB)
- `sessionId`: セッションID

**レスポンス**:
```javascript
{
  success: true,
  data: {
    fileUrl: string,
    fileName: string,
    fileSize: number,
    uploadedAt: string
  }
}
```

**エラーコード**:
- `FILE_TOO_LARGE`: ファイルサイズ超過
- `INVALID_FILE_TYPE`: 無効なファイル形式
- `UPLOAD_FAILED`: アップロード失敗

### 6.2 ファイル検証
エンドポイント:
```
POST /api_files_validate
```

**リクエストボディ**:
```javascript
{
  fileUrl: string,
  sessionId: string
}
```

**レスポンス**:
```javascript
{
  success: true,
  data: {
    isValid: boolean,
    syntaxErrors: string[],
    requirementChecks: {
      [requirement: string]: boolean
    },
    feedback: string
  }
}
```

**エラーコード**:
- `FILE_NOT_ACCESSIBLE`: ファイルにアクセスできない
- `VALIDATION_FAILED`: 検証処理失敗

### 6.3 課題ファイルダウンロードURL生成
エンドポイント:
```
POST /api_files_download_link
```

**リクエストボディ**:
```javascript
{
  scenarioId: string
}
```

**レスポンス**:
```javascript
{
  success: true,
  data: {
    downloadUrl: string,
    expiresAt: string,    // 1時間後
    fileName: string
  }
}
```

## 7. エラーハンドリング

### 7.1 共通エラーコード
- `AUTH_REQUIRED`: 認証が必要
- `AUTH_INVALID_TOKEN`: 無効なトークン
- `PERMISSION_DENIED`: 権限不足
- `INVALID_REQUEST`: 無効なリクエスト
- `RATE_LIMIT_EXCEEDED`: レート制限超過
- `INTERNAL_ERROR`: 内部エラー

### 7.2 エラーレスポンス例
```javascript
{
  success: false,
  error: {
    code: "RATE_LIMIT_EXCEEDED",
    message: "Too many requests. Please try again later."
  },
  timestamp: "2024-01-01T00:00:00.000Z"
}
```

## 8. セキュリティ仕様

### 8.1 認証・認可
- すべてのAPIでFirebase ID Token必須
- トークンの署名検証を実行
- ユーザー権限チェック（自分のリソースのみアクセス可能）

### 8.2 入力検証
- リクエストボディの型チェック
- ファイルサイズ・形式制限
- SQLインジェクション対策（NoSQLだが同様の検証）

### 8.3 CORS設定
```python
# Cloud Functions でのCORS設定例
from flask_cors import CORS
from flask import Flask

app = Flask(__name__)
CORS(app, origins=[
    'https://[project-id].web.app',
    'https://[project-id].firebaseapp.com'
], supports_credentials=True)
```

## 9. 外部API連携

### 9.1 OpenAI API
```python
# AI応答生成での使用例
import openai

response = await openai.ChatCompletion.acreate(
    model='gpt-5',
    messages=[
        {
            'role': 'system', 
            'content': 'あなたはプロジェクトマネージャーとして振る舞ってください。'
        },
        {
            'role': 'user', 
            'content': user_message
        }
    ],
    max_tokens=500,
    temperature=0.7
)
```

## 10. パフォーマンス・制限事項

### 10.1 レスポンス時間目標
- 認証API: 500ms以下
- チャットAPI: 2000ms以下（AI応答含む）
- ファイルAPI: 1000ms以下

### 10.2 同時リクエスト制限
- 1ユーザーあたり: 5同時リクエスト
- 全体: 100同時リクエスト

### 10.3 制約事項
- Cloud Functions の実行時間制限（最大9分）
- メモリ制限（512MB-1GB）
- Python関数のコールドスタート時間
- OpenAI GPT-5 APIのレート制限に依存

この設計は要件定義の必要最低限機能に焦点を当て、シンプルで実装しやすいAPIを提供します。
