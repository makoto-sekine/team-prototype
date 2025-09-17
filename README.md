# チーム開発学習システム

AIとのチャット形式でチーム開発を疑似体験できる学習システムです。

## 概要

このシステムでは以下のことができます：

- **AIプロジェクトマネージャーとの対話**: 実際のプロジェクトで起こりうるコミュニケーションを体験
- **実践的な課題への取り組み**: 実際のファイルを使ったバグ修正や機能追加
- **コードレビューとフィードバック**: AIによる建設的なフィードバックを受けながら学習
- **チーム開発スキルの向上**: 実践的な環境でのスキルアップ

## 技術構成

### フロントエンド
- **React.js (TypeScript)**: UIフレームワーク
- **Firebase SDK**: 認証・データベース・ストレージ連携
- **CSS3**: レスポンシブデザイン

### バックエンド
- **Cloud Functions for Firebase (Python)**: サーバーレスAPI
- **Firestore**: NoSQLデータベース
- **Cloud Storage**: ファイルストレージ
- **Firebase Authentication**: Google OAuth認証

### 外部サービス
- **OpenAI API (GPT-3.5/GPT-5)**: AI応答生成
- **Firebase Hosting**: ホスティング

## プロジェクト構造

```
team-prototype/
├── Documents/                  # 仕様書
│   ├── 要件定義.md
│   ├── システム設計書.md
│   ├── API設計書.md
│   ├── データベース設計書.md
│   ├── 型定義書.md
│   └── 画面設計書.md
├── src/                        # フロントエンドソース
│   ├── components/            # Reactコンポーネント
│   ├── hooks/                 # カスタムフック
│   ├── services/              # API・Firebase連携
│   ├── types/                 # TypeScript型定義
│   └── utils/                 # ユーティリティ
├── functions/                  # Cloud Functions
│   ├── src/                   # Pythonソース
│   ├── main.py                # エントリーポイント
│   └── requirements.txt       # Python依存関係
├── public/                     # 静的ファイル
├── scripts/                    # 初期化スクリプト
└── firebase.json              # Firebase設定
```

## 🚀 セットアップ手順

### 前提条件

以下がインストールされている必要があります：

- **Node.js** (v18以上)
- **Python** (3.11以上)
- **Firebase CLI**
- **Googleアカウント**

### 1. 環境構築

```bash
# 依存関係インストール
npm install

# Python依存関係インストール
cd functions
pip install -r requirements.txt
cd ..
```

### 2. Firebase プロジェクト設定

```bash
# Firebase CLI インストール（未インストールの場合）
npm install -g firebase-tools

# Firebase にログイン
firebase login

# プロジェクトを初期化（既存のプロジェクトを使用する場合）
firebase use --add
```

### 3. Firebase Console での設定

1. **Firebase Console** (https://console.firebase.google.com) にアクセス
2. 新しいプロジェクトを作成、または既存のプロジェクトを選択
3. 以下の機能を有効化：

#### Authentication 設定
- Authentication > Sign-in method
- **Google** プロバイダーを有効化
- 承認済みドメインに localhost と本番ドメインを追加

#### Firestore 設定
- Firestore Database を作成
- **テストモード**で開始（後でセキュリティルールが適用される）

#### Cloud Storage 設定
- Cloud Storage を有効化
- **テストモード**で開始

### 4. 環境変数設定

```bash
# .env ファイルを作成
cp .env.example .env
```

`.env` ファイルを編集し、Firebase Console から取得した値を設定：

```env
# Firebase Configuration
REACT_APP_FIREBASE_API_KEY=your_api_key_here
REACT_APP_FIREBASE_AUTH_DOMAIN=your_project.firebaseapp.com
REACT_APP_FIREBASE_PROJECT_ID=your_project_id
REACT_APP_FIREBASE_STORAGE_BUCKET=your_project.appspot.com
REACT_APP_FIREBASE_MESSAGING_SENDER_ID=your_messaging_sender_id
REACT_APP_FIREBASE_APP_ID=your_app_id

# API Configuration
REACT_APP_API_BASE_URL=https://your-region-your-project.cloudfunctions.net/api

# Environment
REACT_APP_ENVIRONMENT=development
```

### 5. OpenAI API設定

```bash
# Cloud Functions で環境変数設定
firebase functions:config:set openai.api_key="your_openai_api_key"
```

### 6. Firebase セキュリティルール・インデックスをデプロイ

```bash
firebase deploy --only firestore:rules,firestore:indexes,storage
```

### 7. 初期データ投入

```bash
# シナリオデータを初期化
cd scripts
node init-scenarios.js
cd ..
```

## 💻 開発

### ローカル開発サーバー起動

```bash
# フロントエンド開発サーバー（ポート3000）
npm start
```

### Firebase Emulator 使用（推奨）

```bash
# Firebase Emulator Suite 起動
firebase emulators:start
```

これにより以下がローカルで起動します：
- Firestore Emulator
- Authentication Emulator  
- Cloud Functions Emulator
- Storage Emulator

### 環境変数（開発時）

開発時は以下の環境変数も設定可能：

```env
# Emulator使用時
REACT_APP_USE_EMULATOR=true
```

## 🚢 デプロイ

### 本番環境デプロイ

```bash
# ビルド
npm run build

# 全てをデプロイ
firebase deploy

# または個別にデプロイ
firebase deploy --only hosting
firebase deploy --only functions
firebase deploy --only firestore:rules,firestore:indexes
firebase deploy --only storage
```

### デプロイ前チェックリスト

- [ ] 環境変数が正しく設定されている
- [ ] OpenAI APIキーが設定されている  
- [ ] Firebase プロジェクトが正しく選択されている
- [ ] セキュリティルールが適用されている

## 📱 使用方法

### 基本的な流れ

1. **サインイン**: Googleアカウントでサインイン
2. **シナリオ選択**: 左サイドバーから学習したいシナリオを選択
3. **チャット開始**: AIプロジェクトマネージャーとの会話を開始
4. **課題取り組み**: ダウンロードしたファイルで課題に取り組み
5. **ファイル提出**: 完成したファイルをチャットにアップロード
6. **フィードバック**: AIからのレビューとフィードバックを確認

### 利用可能なシナリオ

- **JavaScriptバグ修正チャレンジ**: ショッピングカートのバグを修正
- **Python機能追加チャレンジ**: タスク管理アプリに新機能を追加

### 対応ファイル形式

- JavaScript (.js)
- Python (.py)  
- ZIP圧縮ファイル (.zip)
- テキスト (.txt)
- Markdown (.md)
- JSON (.json)
- HTML (.html)
- CSS (.css)

**ファイルサイズ制限**: 10MB

## 🔧 設定・カスタマイズ

### AIの設定変更

`functions/src/chat/ai_service.py` でAIの設定を変更可能：

```python
response = openai.ChatCompletion.create(
    model='gpt-3.5-turbo',  # モデルを変更
    max_tokens=500,         # トークン数制限
    temperature=0.7,        # 応答の多様性
)
```

### 新しいシナリオの追加

1. `scripts/init-scenarios.js` にシナリオデータを追加
2. サンプルファイルを準備
3. スクリプトを実行

## 🐛 トラブルシューティング

### よくある問題と解決方法

#### 1. 認証エラー

**症状**: サインインができない

**解決方法**:
```bash
# Firebase設定を確認
firebase projects:list
firebase use your-project-id

# 環境変数を確認
cat .env
```

#### 2. Cloud Functions デプロイエラー

**症状**: `firebase deploy --only functions` でエラー

**解決方法**:
```bash
# Python環境を確認
cd functions
python --version  # 3.11以上か確認
pip install -r requirements.txt

# OpenAI APIキーを設定
firebase functions:config:set openai.api_key="your_key"
firebase functions:config:get
```

#### 3. ファイルアップロード失敗

**症状**: ファイルがアップロードできない

**解決方法**:
- ファイルサイズが10MB以下か確認
- 対応ファイル形式か確認  
- ネットワーク接続を確認
- Storage Rules が正しく設定されているか確認

#### 4. AI応答が来ない

**症状**: チャットでAIからの応答がない

**解決方法**:
```bash
# Cloud Functions ログを確認
firebase functions:log

# OpenAI API設定を確認
firebase functions:config:get openai

# APIクォータを確認
# https://platform.openai.com/usage
```

### ログの確認方法

```bash
# Cloud Functions ログ
firebase functions:log

# ブラウザ開発者ツール
# F12 > Console タブでエラーを確認

# Firebase Emulator のログ
# Emulator実行中のターミナルで確認
```

### デバッグモード

開発時は以下の環境変数でデバッグ情報を表示：

```env
REACT_APP_DEBUG=true
```

## 🛡️ セキュリティ

### 実装済みセキュリティ対策

- Firebase Authentication による認証
- Firestore Security Rules によるアクセス制御
- ファイルアップロード時の形式・サイズ検証
- XSS・CSRF対策の実装
- CORS設定による適切なオリジン制御

### セキュリティルールの確認

```bash
# 現在のルールを確認
firebase firestore:rules get
firebase storage:rules get
```

## ⚡ パフォーマンス

### 最適化実装内容

- React.memoによる不要な再レンダリング防止
- Firestore インデックス最適化
- Cloud Functions の軽量化
- 画像・ファイルの遅延読み込み

### パフォーマンス監視

Firebase Console の Performance タブで監視可能

## 🌏 ブラウザ対応

- Chrome (最新版)
- Firefox (最新版)
- Safari (最新版)  
- Edge (最新版)

**注意**: Internet Explorer はサポートしていません

## 📊 制約事項

- **同時ユーザー数**: 10人程度想定
- **ファイルサイズ制限**: 10MB
- **データ保存期間**: 30日間
- **対応言語**: 日本語・英語

## 🤝 開発・コントリビューション

### 開発ワークフロー

1. Feature ブランチを作成
2. 変更を実装・テスト
3. Pull Request を作成
4. コードレビュー後にマージ

### コーディング規約

- **TypeScript**: 型安全性を重視
- **ESLint/Prettier**: 自動フォーマット
- **Component設計**: 原子設計原則に従う
- **アクセシビリティ**: WCAG 2.1 AA準拠

### テスト

```bash
# TypeScriptコンパイル確認
npm run build

# Lintチェック
npm run lint  # 実装されている場合
```

## 📞 サポート

- **バグレポート**: GitHub Issues
- **機能要望**: GitHub Issues  
- **技術的な質問**: README・ドキュメントを確認

## 📄 ライセンス

このプロジェクトは教育目的で作成されました。

---

**開発**: Claude + Human  
**最終更新**: 2024年12月  
**バージョン**: 1.0.0