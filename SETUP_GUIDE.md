# 環境設定ガイド

このガイドでは、チーム開発学習システムのセットアップを詳しく説明します。

## 📋 事前準備

### 必要なアカウント

1. **Googleアカウント** (Firebase用)
2. **OpenAI アカウント** (API利用料は従量課金)

### 必要なソフトウェア

#### 必須
- **Node.js** v18以上 ([公式サイト](https://nodejs.org/))
- **Python** 3.11以上 ([公式サイト](https://www.python.org/))
- **Git** ([公式サイト](https://git-scm.com/))

#### 推奨
- **VS Code** ([公式サイト](https://code.visualstudio.com/))
- **Chrome** または **Firefox** (最新版)

## 🚀 詳細セットアップ手順

### ステップ1: プロジェクトの準備

```bash
# プロジェクトディレクトリに移動
cd /path/to/team-prototype

# 依存関係のインストール
npm install

# Python依存関係のインストール
cd functions
pip install -r requirements.txt
cd ..
```

### ステップ2: Firebase CLI のセットアップ

```bash
# Firebase CLI のインストール
npm install -g firebase-tools

# Firebaseにログイン
firebase login

# ログイン確認
firebase projects:list
```

### ステップ3: Firebase プロジェクトの作成

1. **Firebase Console** にアクセス: https://console.firebase.google.com
2. 「プロジェクトを作成」をクリック
3. プロジェクト名を入力 (例: `team-learning-system`)
4. Google Analytics は任意で設定

### ステップ4: Firebase サービスの有効化

#### Authentication の設定
1. Firebase Console > Authentication > Sign-in method
2. **Google** を有効化
3. 承認済みドメインに以下を追加：
   - `localhost` (開発用)
   - あなたのドメイン (本番用)

#### Firestore Database の設定
1. Firebase Console > Firestore Database
2. 「データベースの作成」
3. **テストモード** で開始 (後でルールを適用)
4. ロケーションを選択 (推奨: asia-northeast1)

#### Cloud Storage の設定
1. Firebase Console > Storage
2. 「始める」
3. **テストモード** で開始
4. ロケーションを選択 (Firestoreと同じ)

### ステップ5: プロジェクト設定の取得

1. Firebase Console > プロジェクトの設定 (歯車アイコン)
2. 「全般」タブ > 「マイアプリ」セクション
3. ウェブアプリを追加（まだ追加していない場合）
4. アプリのニックネームを入力
5. Firebase Hosting は任意
6. **Firebase SDK の設定**をコピー

### ステップ6: 環境変数の設定

```bash
# .env ファイルの作成
cp .env.example .env
```

`.env` ファイルを編集：

```env
# Firebase Configuration (上記でコピーした値を入力)
REACT_APP_FIREBASE_API_KEY=AIzaSyC...
REACT_APP_FIREBASE_AUTH_DOMAIN=your-project.firebaseapp.com
REACT_APP_FIREBASE_PROJECT_ID=your-project
REACT_APP_FIREBASE_STORAGE_BUCKET=your-project.appspot.com
REACT_APP_FIREBASE_MESSAGING_SENDER_ID=123456789
REACT_APP_FIREBASE_APP_ID=1:123456789:web:abcdef

# API Configuration (後で更新)
REACT_APP_API_BASE_URL=https://asia-northeast1-your-project.cloudfunctions.net/api

# Environment
REACT_APP_ENVIRONMENT=development
```

### ステップ7: OpenAI API キーの取得・設定

#### OpenAI API キーの取得
1. https://platform.openai.com/ にアクセス
2. アカウントを作成/ログイン
3. API keys ページでキーを作成
4. キーをコピー（再表示されないため注意）

#### Cloud Functions での設定
```bash
# OpenAI APIキーを設定
firebase functions:config:set openai.api_key="sk-..."

# 設定確認
firebase functions:config:get
```

### ステップ8: Firebaseプロジェクトの関連付け

```bash
# プロジェクトを選択/追加
firebase use --add

# プロジェクトIDを選択
# エイリアス名を入力 (例: default)

# 現在のプロジェクト確認
firebase use
```

### ステップ9: セキュリティルール・インデックスのデプロイ

```bash
# Firestore ルール・インデックスをデプロイ
firebase deploy --only firestore:rules,firestore:indexes

# Storage ルールをデプロイ  
firebase deploy --only storage
```

### ステップ10: 初期データの投入

```bash
# サービスアカウントキーを取得（scripts/init-scenarios.js 用）
# Firebase Console > プロジェクトの設定 > サービスアカウント
# 「新しい秘密鍵の生成」をクリックし、JSONファイルをダウンロード
# ファイルを serviceAccountKey.json としてプロジェクトルートに配置

# シナリオ初期化スクリプト実行
cd scripts
npm install firebase-admin archiver  # 必要な場合
node init-scenarios.js
cd ..
```

## 💻 開発環境での起動

### パターンA: 本番Firebase使用

```bash
# フロントエンドサーバー起動
npm start

# ブラウザで http://localhost:3000 にアクセス
```

### パターンB: Firebase Emulator使用（推奨）

```bash
# Emulator起動（別ターミナル）
firebase emulators:start

# 別ターミナルでフロントエンド起動
npm start

# .env に追加
REACT_APP_USE_EMULATOR=true
```

## 🚢 デプロイ

### 初回デプロイ

```bash
# ビルド
npm run build

# 全てをデプロイ
firebase deploy
```

### デプロイ後の確認

1. デプロイ完了後に表示されるURLにアクセス
2. Google認証でサインイン
3. シナリオが表示されることを確認
4. チャット機能が動作することを確認

## 🔧 トラブルシューティング

### エラー別対処法

#### `Error: Failed to get Firebase project`

```bash
# プロジェクトが正しく設定されているか確認
firebase projects:list
firebase use your-project-id
```

#### `Functions deploy error: python311 not found`

```bash
# Python バージョン確認
python --version  # 3.11以上である必要

# 必要に応じてPythonを更新
# macOS
brew install python@3.11

# Ubuntu/Debian
sudo apt update
sudo apt install python3.11
```

#### `OpenAI API Error: Invalid API Key`

```bash
# APIキー設定確認
firebase functions:config:get openai

# 再設定
firebase functions:config:set openai.api_key="正しいキー"
firebase deploy --only functions
```

#### `Firestore permission denied`

```bash
# セキュリティルール確認
firebase firestore:rules get

# ルール再デプロイ
firebase deploy --only firestore:rules
```

### ログの確認方法

```bash
# Cloud Functions ログ
firebase functions:log

# 特定の関数のログ
firebase functions:log --only api

# リアルタイムログ
firebase functions:log --follow
```

## 🔒 セキュリティ設定

### 本番環境での追加設定

#### Firestore セキュリティルール
現在のルールは開発用です。本番では以下を確認：

```javascript
// firestore.rules
rules_version = '2';
service cloud.firestore {
  match /databases/{database}/documents {
    match /users/{userId} {
      allow read, write: if request.auth != null && request.auth.uid == userId;
    }
    // 他のルールも同様に制限
  }
}
```

#### 承認済みドメイン
Firebase Console > Authentication > Settings > Authorized domains
本番ドメインのみを許可

#### CORS設定
`functions/main.py` でドメインを制限：

```python
CORS(app, origins=[
    'https://your-production-domain.com'  # 本番ドメインのみ
], supports_credentials=True)
```

## 📊 監視・メンテナンス

### パフォーマンス監視

1. Firebase Console > Performance
2. Google Analytics (設定している場合)
3. Cloud Functions metrics

### コスト監視

1. Firebase Console > 使用量と請求
2. Cloud Functions の実行時間・回数
3. OpenAI API の使用量

### 定期メンテナンス

```bash
# 古いデータの削除（30日以上）
# scripts/cleanup.js を作成して定期実行

# ログの確認
firebase functions:log --since 1d

# セキュリティアップデート
npm audit
pip list --outdated
```

## 💡 開発Tips

### VS Code 拡張機能（推奨）

- ES7+ React/Redux/React-Native snippets
- TypeScript Importer
- Prettier - Code formatter
- Python
- Firebase

### デバッグ

```bash
# TypeScript コンパイルエラー確認
npx tsc --noEmit

# React開発ツール
# ブラウザ拡張機能をインストール

# Firebase Emulator UI
# http://localhost:4000 でエミュレーター管理画面
```

### 効率的な開発

```bash
# 自動リロード付きでFunction開発
firebase emulators:start --only functions
# 別ターミナル
firebase deploy --only functions --watch

# 型チェック
npm run type-check  # package.jsonに設定している場合
```

## 📞 サポート

問題が解決しない場合：

1. **README.md** の FAQ を確認
2. **Firebase Documentation** を参照
3. **OpenAI Documentation** を参照
4. **GitHub Issues** で質問

---

このガイドでセットアップできない場合は、具体的なエラーメッセージと共にお知らせください。