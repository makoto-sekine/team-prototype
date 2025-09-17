#!/usr/bin/env node

/**
 * Scenario Initialization Script
 * Firestore にデフォルトのシナリオを作成し、
 * 課題ファイルは Firebase Hosting 配信用に `public/scenarios/...` に配置します。
 */

const fs = require('fs');
const fsp = require('fs/promises');
const path = require('path');
const archiver = require('archiver');
const admin = require('firebase-admin');

// Firebase Admin SDK の初期化
function initFirebaseAdmin() {
  const projectId = process.env.GCLOUD_PROJECT || process.env.GCP_PROJECT || process.env.FIREBASE_PROJECT || undefined;
  const saPath = path.join(__dirname, '../serviceAccountKey.json');
  try {
    if (fs.existsSync(saPath)) {
      const serviceAccount = require(saPath);
      admin.initializeApp({
        credential: admin.credential.cert(serviceAccount),
        projectId: serviceAccount.project_id || projectId,
      });
      return;
    }
  } catch (e) {
    // 続行（次の初期化方法へフォールバック）
  }

  // サービスアカウントがない場合（エミュレータ想定）
  admin.initializeApp({
    projectId: projectId || 'demo-project',
  });
}

initFirebaseAdmin();

const db = admin.firestore();

// デフォルトシナリオデータ
const scenarios = [
  {
    id: 'bug-fix-01',
    title: 'JavaScriptバグ修正チャレンジ',
    description: 'ショッピングカートのJavaScriptコードに含まれる複数のバグを見つけて修正してください。',
    difficulty: 'beginner',
    downloadFileUrl: '',
    requirements: [
      '計算ミスを修正する',
      'null/undefinedエラーを解決する',
      'イベントハンドラーの問題を修正する',
      'コメントで修正箇所を明記する'
    ],
    checkPoints: [
      '構文エラーがないか',
      '期待される動作をするか',
      'エラーハンドリングが適切か',
      'コードの可読性は良いか'
    ],
    isActive: true,
    createdAt: admin.firestore.FieldValue.serverTimestamp()
  },
  {
    id: 'feature-add-01',
    title: 'Python機能追加チャレンジ',
    description: 'Pythonで書かれたタスク管理アプリケーションに新しい機能を追加してください。',
    difficulty: 'intermediate',
    downloadFileUrl: '',
    requirements: [
      'タスクの優先度設定機能を実装する',
      '期限切れタスクの自動検出を追加する',
      'タスクの統計情報を表示する機能を実装する',
      '既存のコードスタイルに合わせる'
    ],
    checkPoints: [
      '新機能が正しく動作するか',
      'エラーハンドリングが適切か',
      'コードの品質は適切か',
      '既存機能に影響を与えていないか'
    ],
    isActive: true,
    createdAt: admin.firestore.FieldValue.serverTimestamp()
  }
];

// サンプルファイルの内容
const sampleFiles = {
  'bug-fix-01': {
    'shopping-cart.js': `
// ショッピングカートのJavaScriptコード
// このコードにはいくつかのバグが含まれています

class ShoppingCart {
  constructor() {
    this.items = [];
    this.total = 0;
  }

  addItem(product, quantity) {
    // バグ1: quantityの型チェックが不十分
    const item = {
      id: product.id,
      name: product.name,
      price: product.price,
      quantity: quantity,
      subtotal: product.price * quantity
    };
    
    this.items.push(item);
    this.updateTotal();
  }

  removeItem(productId) {
    // バグ2: 存在しないアイテムを削除しようとしたときの処理が不適切
    const index = this.items.findIndex(item => item.id === productId);
    this.items.splice(index, 1);
    this.updateTotal();
  }

  updateQuantity(productId, newQuantity) {
    // バグ3: 数量が0以下の場合の処理が不適切
    const item = this.items.find(item => item.id === productId);
    item.quantity = newQuantity;
    item.subtotal = item.price * newQuantity;
    this.updateTotal();
  }

  updateTotal() {
    // バグ4: 合計計算にエラーがある
    this.total = this.items.reduce((sum, item) => sum + item.subtotal, 0);
  }

  applyDiscount(percentage) {
    // バグ5: パーセンテージの計算が間違っている
    this.total = this.total * (percentage / 100);
  }

  getTotal() {
    return this.total;
  }
}

// バグ6: イベントリスナーの設定に問題がある
document.addEventListener('DOMContentLoaded', function() {
  const cart = new ShoppingCart();
  
  document.getElementById('add-button').addEventListener('click', function() {
    const productId = document.getElementById('product-id').value;
    const quantity = document.getElementById('quantity').value;
    
    // バグ7: 商品データの取得でエラーが発生する可能性
    const product = getProductById(productId);
    cart.addItem(product, quantity);
    updateDisplay();
  });
});

function getProductById(id) {
  // 模擬的な商品データ
  const products = {
    '1': { id: '1', name: 'ノートPC', price: 80000 },
    '2': { id: '2', name: 'マウス', price: 2000 },
    '3': { id: '3', name: 'キーボード', price: 5000 }
  };
  
  return products[id];
}

function updateDisplay() {
  // 表示更新のロジック（実装は省略）
  console.log('カート表示を更新しました');
}
`,
    'README.md': `
# ショッピングカートバグ修正チャレンジ

## 概要
このJavaScriptコードには複数のバグが含まれています。
各バグを見つけて修正してください。

## バグの種類
1. 型チェック・バリデーション不足
2. エラーハンドリング不足
3. 計算ミス
4. null/undefined参照エラー
5. イベントハンドリングの問題

## 修正方法
1. コードを読んで問題を特定する
2. 適切な修正を行う
3. コメントで修正箇所と理由を記載する
4. テストして動作を確認する

## 提出方法
修正したJavaScriptファイルをアップロードしてください。
`
  },
  'feature-add-01': {
    'task_manager.py': `
#!/usr/bin/env python3
"""
タスク管理アプリケーション
このコードに新しい機能を追加してください
"""

import datetime
import json
from typing import List, Dict, Optional

class Task:
    def __init__(self, title: str, description: str = "", due_date: Optional[str] = None):
        self.id = self._generate_id()
        self.title = title
        self.description = description
        self.due_date = due_date
        self.completed = False
        self.created_at = datetime.datetime.now().isoformat()
        # TODO: 優先度フィールドを追加
        # self.priority = priority

    def _generate_id(self) -> str:
        """一意のIDを生成"""
        import uuid
        return str(uuid.uuid4())[:8]

    def mark_completed(self):
        """タスクを完了にマーク"""
        self.completed = True

    def to_dict(self) -> Dict:
        """辞書形式に変換"""
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'due_date': self.due_date,
            'completed': self.completed,
            'created_at': self.created_at
            # TODO: 優先度を辞書に追加
        }

class TaskManager:
    def __init__(self):
        self.tasks: List[Task] = []

    def add_task(self, title: str, description: str = "", due_date: Optional[str] = None) -> Task:
        """新しいタスクを追加"""
        # TODO: 優先度パラメータを追加
        task = Task(title, description, due_date)
        self.tasks.append(task)
        return task

    def get_task(self, task_id: str) -> Optional[Task]:
        """IDでタスクを取得"""
        for task in self.tasks:
            if task.id == task_id:
                return task
        return None

    def list_tasks(self, completed: Optional[bool] = None) -> List[Task]:
        """タスク一覧を取得"""
        if completed is None:
            return self.tasks
        return [task for task in self.tasks if task.completed == completed]

    def delete_task(self, task_id: str) -> bool:
        """タスクを削除"""
        task = self.get_task(task_id)
        if task:
            self.tasks.remove(task)
            return True
        return False

    # TODO: 以下の機能を実装してください
    
    def get_overdue_tasks(self) -> List[Task]:
        """期限切れのタスクを取得"""
        # 実装してください
        pass

    def get_tasks_by_priority(self, priority: str) -> List[Task]:
        """優先度でタスクを絞り込み"""
        # 実装してください
        pass

    def get_task_statistics(self) -> Dict:
        """タスクの統計情報を取得"""
        # 以下の情報を含む辞書を返してください:
        # - 総タスク数
        # - 完了タスク数
        # - 未完了タスク数
        # - 期限切れタスク数
        # - 優先度別タスク数
        pass

    def save_to_file(self, filename: str):
        """タスクをファイルに保存"""
        data = [task.to_dict() for task in self.tasks]
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def load_from_file(self, filename: str):
        """ファイルからタスクを読み込み"""
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            self.tasks = []
            for task_data in data:
                task = Task(task_data['title'], task_data.get('description', ''))
                task.id = task_data['id']
                task.due_date = task_data.get('due_date')
                task.completed = task_data.get('completed', False)
                task.created_at = task_data.get('created_at')
                # TODO: 優先度の読み込み処理を追加
                self.tasks.append(task)
        except FileNotFoundError:
            print(f"ファイル {filename} が見つかりません")
        except json.JSONDecodeError:
            print(f"ファイル {filename} の形式が正しくありません")

def main():
    """メイン関数"""
    manager = TaskManager()
    
    # サンプルタスクを追加
    manager.add_task("プロジェクト企画書作成", "来週のプレゼン用", "2024-02-01")
    manager.add_task("コードレビュー", "新機能のコードを確認")
    manager.add_task("ドキュメント更新", due_date="2024-01-30")
    
    # TODO: 新しい機能のテストコードを追加してください
    
    print("タスク管理アプリケーション")
    print("=" * 30)
    
    # 全タスクを表示
    for task in manager.list_tasks():
        print(f"ID: {task.id}")
        print(f"タイトル: {task.title}")
        print(f"説明: {task.description}")
        print(f"期限: {task.due_date or '未設定'}")
        print(f"状態: {'完了' if task.completed else '未完了'}")
        print("-" * 20)

if __name__ == "__main__":
    main()
`,
    'requirements.txt': `
# タスク管理アプリケーションの依存関係
# 必要に応じて追加してください
`,
    'README.md': `
# Python機能追加チャレンジ

## 概要
このPythonタスク管理アプリケーションに新しい機能を追加してください。

## 追加する機能
1. タスクの優先度設定（高・中・低）
2. 期限切れタスクの自動検出
3. タスクの統計情報表示
4. 優先度によるタスク絞り込み

## 実装方針
1. 既存のコード構造を理解する
2. TODOコメントを参考に機能を実装する
3. 適切なエラーハンドリングを追加する
4. テストコードで動作を確認する

## 提出方法
修正・追加したPythonファイルをアップロードしてください。
`
  }
};

const hostingRoot = path.join(__dirname, '../public');

async function ensureDir(dirPath) {
  await fsp.mkdir(dirPath, { recursive: true });
}

async function createSampleFile(scenarioId, fileName, content) {
  try {
    const scenarioDir = path.join(hostingRoot, 'scenarios', scenarioId);
    await ensureDir(scenarioDir);
    const filePath = path.join(scenarioDir, fileName);
    await fsp.writeFile(filePath, content, 'utf8');
    console.log(`Created sample file: public/scenarios/${scenarioId}/${fileName}`);
    // build 配下にも反映（Hosting の public が build の場合に即反映したいとき）
    const buildRoot = path.join(__dirname, '../build');
    const buildScenarioDir = path.join(buildRoot, 'scenarios', scenarioId);
    if (fs.existsSync(buildRoot)) {
      await ensureDir(buildScenarioDir);
      await fsp.writeFile(path.join(buildScenarioDir, fileName), content, 'utf8');
      console.log(`Mirrored sample file to build/scenarios/${scenarioId}/${fileName}`);
    }
    return true;
  } catch (error) {
    console.error(`Failed to create sample file ${fileName}:`, error);
    return false;
  }
}

async function createZipFile(scenarioId, files) {
  try {
    const scenarioDir = path.join(hostingRoot, 'scenarios', scenarioId);
    await ensureDir(scenarioDir);
    const zipPath = path.join(scenarioDir, 'task-files.zip');

    await new Promise((resolve, reject) => {
      const output = fs.createWriteStream(zipPath);
      const archive = archiver('zip', { zlib: { level: 9 } });
      output.on('close', resolve);
      output.on('error', reject);
      archive.on('error', reject);
      archive.pipe(output);

      for (const [fileName, content] of Object.entries(files)) {
        archive.append(content, { name: fileName });
      }

      archive.finalize();
    });

    console.log(`Created ZIP file: public/scenarios/${scenarioId}/task-files.zip`);
    // build 配下にも反映
    const buildRoot = path.join(__dirname, '../build');
    if (fs.existsSync(buildRoot)) {
      const buildScenarioDir = path.join(buildRoot, 'scenarios', scenarioId);
      await ensureDir(buildScenarioDir);
      await fsp.copyFile(zipPath, path.join(buildScenarioDir, 'task-files.zip'));
      console.log(`Mirrored ZIP to build/scenarios/${scenarioId}/task-files.zip`);
    }
    // Hosting での公開パス（相対パス）を返す
    return `/scenarios/${scenarioId}/task-files.zip`;
  } catch (error) {
    console.error(`Failed to create ZIP file for ${scenarioId}:`, error);
    return null;
  }
}

async function initializeScenarios() {
  console.log('Initializing scenarios...');
  
  try {
    // 既存のシナリオをチェック
    const existingScenarios = await db.collection('scenarios').get();
    if (!existingScenarios.empty) {
      console.log('Scenarios already exist. Skipping initialization.');
      return;
    }
    
    // シナリオとファイルを作成（Hosting 配信用に public/ 配下へ配置）
    for (const scenario of scenarios) {
      console.log(`Creating scenario: ${scenario.id}`);
      
      // サンプルファイルを作成
      if (sampleFiles[scenario.id]) {
        const files = sampleFiles[scenario.id];
        
        // 個別ファイルを作成
        for (const [fileName, content] of Object.entries(files)) {
          await createSampleFile(scenario.id, fileName, content);
        }
        
        // ZIPファイルを作成（Hosting から配信される相対URLを設定）
        const publicZipRelativePath = await createZipFile(scenario.id, files);
        if (publicZipRelativePath) {
          scenario.downloadFileUrl = publicZipRelativePath;
        }
      }
      
      // Firestoreにシナリオを保存
      await db.collection('scenarios').doc(scenario.id).set(scenario);
      console.log(`Scenario ${scenario.id} created successfully`);
    }
    
    console.log('All scenarios initialized successfully!');
    
  } catch (error) {
    console.error('Failed to initialize scenarios:', error);
    process.exit(1);
  }
}

// メイン実行
if (require.main === module) {
  initializeScenarios()
    .then(() => {
      console.log('Scenario initialization completed');
      process.exit(0);
    })
    .catch((error) => {
      console.error('Scenario initialization failed:', error);
      process.exit(1);
    });
}

module.exports = { initializeScenarios };
