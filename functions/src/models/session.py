from datetime import datetime
from typing import Optional, Dict, Any, List
from firebase_admin import firestore
import uuid

class ChatSession:
    """チャットセッションモデル"""
    
    STATUS_STARTED = 'started'
    STATUS_IN_PROGRESS = 'in_progress'
    STATUS_COMPLETED = 'completed'
    STATUS_FAILED = 'failed'
    
    VALID_STATUSES = [STATUS_STARTED, STATUS_IN_PROGRESS, STATUS_COMPLETED, STATUS_FAILED]
    
    def __init__(self, user_id: str, scenario_id: str):
        self.id = str(uuid.uuid4())
        self.user_id = user_id
        self.scenario_id = scenario_id
        self.status = self.STATUS_STARTED
        self.started_at = datetime.utcnow()
        self.completed_at = None
        self.last_activity_at = datetime.utcnow()
        self.submitted_file_url = None
        self.feedback = None
        self.score = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Firestoreに保存する形式に変換"""
        return {
            'id': self.id,
            'userId': self.user_id,
            'scenarioId': self.scenario_id,
            'status': self.status,
            'startedAt': self.started_at,
            'completedAt': self.completed_at,
            'lastActivityAt': self.last_activity_at,
            'submittedFileUrl': self.submitted_file_url,
            'feedback': self.feedback,
            'score': self.score
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'ChatSession':
        """Firestoreのデータからインスタンスを作成"""
        session = cls(
            user_id=data['userId'],
            scenario_id=data['scenarioId']
        )
        
        session.id = data['id']
        session.status = data.get('status', cls.STATUS_STARTED)
        session.started_at = data.get('startedAt', datetime.utcnow())
        session.completed_at = data.get('completedAt')
        session.last_activity_at = data.get('lastActivityAt', datetime.utcnow())
        session.submitted_file_url = data.get('submittedFileUrl')
        session.feedback = data.get('feedback')
        session.score = data.get('score')
        
        return session
    
    def save(self, db: firestore.Client) -> bool:
        """Firestoreに保存"""
        try:
            session_ref = db.collection('sessions').document(self.id)
            session_ref.set(self.to_dict())
            return True
        except Exception:
            return False
    
    def update_status(self, db: firestore.Client, new_status: str) -> bool:
        """ステータスを更新"""
        if new_status not in self.VALID_STATUSES:
            return False
        
        try:
            update_data = {
                'status': new_status,
                'lastActivityAt': firestore.SERVER_TIMESTAMP
            }
            
            if new_status == self.STATUS_COMPLETED:
                update_data['completedAt'] = firestore.SERVER_TIMESTAMP
            
            session_ref = db.collection('sessions').document(self.id)
            session_ref.update(update_data)
            
            self.status = new_status
            if new_status == self.STATUS_COMPLETED:
                self.completed_at = datetime.utcnow()
            
            return True
        except Exception:
            return False
    
    def update_activity(self, db: firestore.Client) -> bool:
        """最終活動時刻を更新"""
        try:
            session_ref = db.collection('sessions').document(self.id)
            session_ref.update({
                'lastActivityAt': firestore.SERVER_TIMESTAMP
            })
            self.last_activity_at = datetime.utcnow()
            return True
        except Exception:
            return False
    
    def set_submitted_file(self, db: firestore.Client, file_url: str) -> bool:
        """提出ファイルURLを設定"""
        try:
            session_ref = db.collection('sessions').document(self.id)
            session_ref.update({
                'submittedFileUrl': file_url,
                'lastActivityAt': firestore.SERVER_TIMESTAMP
            })
            self.submitted_file_url = file_url
            return True
        except Exception:
            return False
    
    def set_feedback(self, db: firestore.Client, feedback: str, score: int = None) -> bool:
        """フィードバックと評価を設定"""
        try:
            update_data = {
                'feedback': feedback,
                'lastActivityAt': firestore.SERVER_TIMESTAMP
            }
            
            if score is not None:
                update_data['score'] = score
            
            session_ref = db.collection('sessions').document(self.id)
            session_ref.update(update_data)
            
            self.feedback = feedback
            if score is not None:
                self.score = score
            
            return True
        except Exception:
            return False
    
    def get_messages(self, db: firestore.Client, limit: int = 50) -> List[Dict[str, Any]]:
        """セッションのメッセージを取得"""
        try:
            messages_ref = db.collection('sessions').document(self.id) \
                           .collection('messages') \
                           .order_by('timestamp', direction=firestore.Query.ASCENDING) \
                           .limit(limit)
            
            messages = []
            for doc in messages_ref.get():
                messages.append(doc.to_dict())
            
            return messages
        except Exception:
            return []
    
    def add_message(self, db: firestore.Client, sender: str, content: str, 
                   message_type: str = 'text', file_url: str = None, file_name: str = None) -> Optional[str]:
        """メッセージを追加"""
        try:
            message_ref = db.collection('sessions').document(self.id) \
                           .collection('messages').document()
            
            message_data = {
                'id': message_ref.id,
                'sessionId': self.id,
                'sender': sender,
                'content': content,
                'type': message_type,
                'timestamp': firestore.SERVER_TIMESTAMP
            }
            
            if file_url:
                message_data['fileUrl'] = file_url
            if file_name:
                message_data['fileName'] = file_name
            
            message_ref.set(message_data)
            
            # セッションの最終活動時刻を更新
            self.update_activity(db)
            
            return message_ref.id
        except Exception:
            return None
    
    @staticmethod
    def get_by_id(db: firestore.Client, session_id: str) -> Optional['ChatSession']:
        """IDからセッションを取得"""
        try:
            session_ref = db.collection('sessions').document(session_id)
            session_doc = session_ref.get()
            
            if session_doc.exists:
                return ChatSession.from_dict(session_doc.to_dict())
            return None
        except Exception:
            return None
    
    @staticmethod
    def get_active_session_for_user(db: firestore.Client, user_id: str) -> Optional['ChatSession']:
        """ユーザーのアクティブなセッションを取得"""
        try:
            active_sessions_ref = db.collection('sessions') \
                                   .where('userId', '==', user_id) \
                                   .where('status', 'in', [ChatSession.STATUS_STARTED, ChatSession.STATUS_IN_PROGRESS]) \
                                   .limit(1)
            
            active_sessions = active_sessions_ref.get()
            
            if active_sessions:
                return ChatSession.from_dict(active_sessions[0].to_dict())
            return None
        except Exception:
            return None
    
    @staticmethod
    def get_user_sessions(db: firestore.Client, user_id: str, limit: int = 10) -> List['ChatSession']:
        """ユーザーのセッション履歴を取得"""
        try:
            sessions_ref = db.collection('sessions') \
                            .where('userId', '==', user_id) \
                            .order_by('lastActivityAt', direction=firestore.Query.DESCENDING) \
                            .limit(limit)
            
            sessions = []
            for doc in sessions_ref.get():
                sessions.append(ChatSession.from_dict(doc.to_dict()))
            
            return sessions
        except Exception:
            return []
    
    def is_active(self) -> bool:
        """セッションがアクティブかどうか"""
        return self.status in [self.STATUS_STARTED, self.STATUS_IN_PROGRESS]
    
    def is_completed(self) -> bool:
        """セッションが完了しているかどうか"""
        return self.status == self.STATUS_COMPLETED
    
    def duration_minutes(self) -> float:
        """セッション継続時間（分）"""
        if self.completed_at:
            delta = self.completed_at - self.started_at
        else:
            delta = datetime.utcnow() - self.started_at
        
        return delta.total_seconds() / 60
    
    def is_valid(self) -> bool:
        """セッションデータの有効性チェック"""
        return (
            self.id and
            self.user_id and
            self.scenario_id and
            self.status in self.VALID_STATUSES
        )