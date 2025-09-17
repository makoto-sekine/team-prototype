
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
