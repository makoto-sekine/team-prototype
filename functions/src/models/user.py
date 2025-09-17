from datetime import datetime
from typing import Optional, Dict, Any
from firebase_admin import firestore

class User:
    """ユーザーモデル"""
    
    def __init__(self, uid: str, email: str, display_name: str, photo_url: str = None):
        self.uid = uid
        self.email = email
        self.display_name = display_name
        self.photo_url = photo_url
        self.created_at = datetime.utcnow()
        self.last_login_at = datetime.utcnow()
        self.current_scenario = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Firestoreに保存する形式に変換"""
        return {
            'uid': self.uid,
            'email': self.email,
            'displayName': self.display_name,
            'photoURL': self.photo_url,
            'createdAt': self.created_at,
            'lastLoginAt': self.last_login_at,
            'currentScenario': self.current_scenario
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'User':
        """Firestoreのデータからインスタンスを作成"""
        user = cls(
            uid=data['uid'],
            email=data['email'],
            display_name=data['displayName'],
            photo_url=data.get('photoURL')
        )
        
        user.created_at = data.get('createdAt', datetime.utcnow())
        user.last_login_at = data.get('lastLoginAt', datetime.utcnow())
        user.current_scenario = data.get('currentScenario')
        
        return user
    
    def save(self, db: firestore.Client) -> bool:
        """Firestoreに保存"""
        try:
            user_ref = db.collection('users').document(self.uid)
            user_ref.set(self.to_dict())
            return True
        except Exception:
            return False
    
    def update_last_login(self, db: firestore.Client) -> bool:
        """最終ログイン時刻を更新"""
        try:
            user_ref = db.collection('users').document(self.uid)
            user_ref.update({
                'lastLoginAt': firestore.SERVER_TIMESTAMP
            })
            return True
        except Exception:
            return False
    
    def set_current_scenario(self, db: firestore.Client, scenario_id: Optional[str]) -> bool:
        """現在のシナリオを設定"""
        try:
            user_ref = db.collection('users').document(self.uid)
            user_ref.update({
                'currentScenario': scenario_id
            })
            self.current_scenario = scenario_id
            return True
        except Exception:
            return False
    
    @staticmethod
    def get_by_uid(db: firestore.Client, uid: str) -> Optional['User']:
        """UIDからユーザーを取得"""
        try:
            user_ref = db.collection('users').document(uid)
            user_doc = user_ref.get()
            
            if user_doc.exists:
                return User.from_dict(user_doc.to_dict())
            return None
        except Exception:
            return None
    
    @staticmethod
    def create_or_update(db: firestore.Client, auth_data: Dict[str, Any]) -> Optional['User']:
        """認証データからユーザーを作成または更新"""
        try:
            uid = auth_data['uid']
            email = auth_data.get('email', '')
            display_name = auth_data.get('name', auth_data.get('display_name', ''))
            photo_url = auth_data.get('picture', auth_data.get('photo_url'))
            
            # 既存ユーザーをチェック
            existing_user = User.get_by_uid(db, uid)
            
            if existing_user:
                # 最終ログイン時刻を更新
                existing_user.update_last_login(db)
                return existing_user
            else:
                # 新規ユーザー作成
                new_user = User(
                    uid=uid,
                    email=email,
                    display_name=display_name,
                    photo_url=photo_url
                )
                
                if new_user.save(db):
                    return new_user
                return None
                
        except Exception:
            return None
    
    def get_user_sessions(self, db: firestore.Client, limit: int = 10):
        """ユーザーのセッション履歴を取得"""
        try:
            sessions_ref = db.collection('sessions') \
                            .where('userId', '==', self.uid) \
                            .order_by('lastActivityAt', direction=firestore.Query.DESCENDING) \
                            .limit(limit)
            
            sessions = []
            for doc in sessions_ref.get():
                sessions.append(doc.to_dict())
            
            return sessions
        except Exception:
            return []
    
    def get_active_session(self, db: firestore.Client):
        """アクティブなセッションを取得"""
        try:
            active_sessions_ref = db.collection('sessions') \
                                   .where('userId', '==', self.uid) \
                                   .where('status', 'in', ['started', 'in_progress']) \
                                   .limit(1)
            
            active_sessions = active_sessions_ref.get()
            
            if active_sessions:
                return active_sessions[0].to_dict()
            return None
        except Exception:
            return None
    
    def is_valid(self) -> bool:
        """ユーザーデータの有効性チェック"""
        return (
            self.uid and 
            self.email and 
            self.display_name and
            '@' in self.email
        )