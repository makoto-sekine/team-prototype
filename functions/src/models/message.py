from datetime import datetime
from typing import Optional, Dict, Any, List
from firebase_admin import firestore
import uuid

class Message:
    """チャットメッセージモデル"""
    
    SENDER_USER = 'user'
    SENDER_AI = 'ai'
    
    TYPE_TEXT = 'text'
    TYPE_FILE = 'file'
    TYPE_DOWNLOAD_LINK = 'download_link'
    
    VALID_SENDERS = [SENDER_USER, SENDER_AI]
    VALID_TYPES = [TYPE_TEXT, TYPE_FILE, TYPE_DOWNLOAD_LINK]
    
    def __init__(self, session_id: str, sender: str, content: str, message_type: str = TYPE_TEXT):
        self.id = str(uuid.uuid4())
        self.session_id = session_id
        self.sender = sender
        self.content = content
        self.type = message_type
        self.file_url = None
        self.file_name = None
        self.timestamp = datetime.utcnow()
    
    def to_dict(self) -> Dict[str, Any]:
        """Firestoreに保存する形式に変換"""
        data = {
            'id': self.id,
            'sessionId': self.session_id,
            'sender': self.sender,
            'content': self.content,
            'type': self.type,
            'timestamp': self.timestamp
        }
        
        if self.file_url:
            data['fileUrl'] = self.file_url
        if self.file_name:
            data['fileName'] = self.file_name
        
        return data
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Message':
        """Firestoreのデータからインスタンスを作成"""
        message = cls(
            session_id=data['sessionId'],
            sender=data['sender'],
            content=data['content'],
            message_type=data.get('type', cls.TYPE_TEXT)
        )
        
        message.id = data['id']
        message.file_url = data.get('fileUrl')
        message.file_name = data.get('fileName')
        message.timestamp = data.get('timestamp', datetime.utcnow())
        
        return message
    
    def save(self, db: firestore.Client) -> bool:
        """Firestoreに保存"""
        try:
            message_ref = db.collection('sessions').document(self.session_id) \
                           .collection('messages').document(self.id)
            message_ref.set(self.to_dict())
            return True
        except Exception:
            return False
    
    def set_file_info(self, file_url: str, file_name: str = None):
        """ファイル情報を設定"""
        self.file_url = file_url
        self.file_name = file_name
        self.type = self.TYPE_FILE
    
    @staticmethod
    def create_user_message(session_id: str, content: str, message_type: str = TYPE_TEXT) -> 'Message':
        """ユーザーメッセージを作成"""
        return Message(session_id, Message.SENDER_USER, content, message_type)
    
    @staticmethod
    def create_ai_message(session_id: str, content: str, message_type: str = TYPE_TEXT) -> 'Message':
        """AIメッセージを作成"""
        return Message(session_id, Message.SENDER_AI, content, message_type)
    
    @staticmethod
    def create_file_message(session_id: str, sender: str, file_url: str, file_name: str = None) -> 'Message':
        """ファイルメッセージを作成"""
        content = f"ファイルがアップロードされました: {file_name or 'ファイル'}"
        message = Message(session_id, sender, content, Message.TYPE_FILE)
        message.file_url = file_url
        message.file_name = file_name
        return message
    
    @staticmethod
    def create_download_link_message(session_id: str, download_url: str, file_name: str) -> 'Message':
        """ダウンロードリンクメッセージを作成"""
        content = f"課題ファイルをダウンロードできます: {file_name}"
        message = Message(session_id, Message.SENDER_AI, content, Message.TYPE_DOWNLOAD_LINK)
        message.file_url = download_url
        message.file_name = file_name
        return message
    
    @staticmethod
    def get_by_id(db: firestore.Client, session_id: str, message_id: str) -> Optional['Message']:
        """IDからメッセージを取得"""
        try:
            message_ref = db.collection('sessions').document(session_id) \
                           .collection('messages').document(message_id)
            message_doc = message_ref.get()
            
            if message_doc.exists:
                return Message.from_dict(message_doc.to_dict())
            return None
        except Exception:
            return None
    
    @staticmethod
    def get_session_messages(db: firestore.Client, session_id: str, limit: int = 50) -> List['Message']:
        """セッションの全メッセージを取得"""
        try:
            messages_ref = db.collection('sessions').document(session_id) \
                           .collection('messages') \
                           .order_by('timestamp', direction=firestore.Query.ASCENDING) \
                           .limit(limit)
            
            messages = []
            for doc in messages_ref.get():
                messages.append(Message.from_dict(doc.to_dict()))
            
            return messages
        except Exception:
            return []
    
    @staticmethod
    def get_recent_messages(db: firestore.Client, session_id: str, count: int = 10) -> List['Message']:
        """セッションの最新メッセージを取得"""
        try:
            messages_ref = db.collection('sessions').document(session_id) \
                           .collection('messages') \
                           .order_by('timestamp', direction=firestore.Query.DESCENDING) \
                           .limit(count)
            
            messages = []
            for doc in messages_ref.get():
                messages.append(Message.from_dict(doc.to_dict()))
            
            # 時系列順に並び替え
            messages.reverse()
            return messages
        except Exception:
            return []
    
    @staticmethod
    def count_session_messages(db: firestore.Client, session_id: str) -> int:
        """セッションのメッセージ数をカウント"""
        try:
            messages_ref = db.collection('sessions').document(session_id).collection('messages')
            messages = messages_ref.get()
            return len(messages)
        except Exception:
            return 0
    
    @staticmethod
    def get_file_messages(db: firestore.Client, session_id: str) -> List['Message']:
        """セッションのファイルメッセージのみを取得"""
        try:
            messages_ref = db.collection('sessions').document(session_id) \
                           .collection('messages') \
                           .where('type', '==', Message.TYPE_FILE) \
                           .order_by('timestamp', direction=firestore.Query.ASCENDING)
            
            messages = []
            for doc in messages_ref.get():
                messages.append(Message.from_dict(doc.to_dict()))
            
            return messages
        except Exception:
            return []
    
    def is_from_user(self) -> bool:
        """ユーザーからのメッセージかどうか"""
        return self.sender == self.SENDER_USER
    
    def is_from_ai(self) -> bool:
        """AIからのメッセージかどうか"""
        return self.sender == self.SENDER_AI
    
    def has_file(self) -> bool:
        """ファイルが添付されているかどうか"""
        return self.type == self.TYPE_FILE and self.file_url is not None
    
    def is_download_link(self) -> bool:
        """ダウンロードリンクメッセージかどうか"""
        return self.type == self.TYPE_DOWNLOAD_LINK
    
    def get_content_preview(self, max_length: int = 100) -> str:
        """メッセージ内容のプレビューを取得"""
        if len(self.content) <= max_length:
            return self.content
        return self.content[:max_length] + "..."
    
    def is_valid(self) -> bool:
        """メッセージデータの有効性チェック"""
        return (
            self.id and
            self.session_id and
            self.sender in self.VALID_SENDERS and
            self.type in self.VALID_TYPES and
            self.content and
            self.timestamp
        )