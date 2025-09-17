from flask import request, jsonify
import firebase_admin
from firebase_admin import firestore
from src.chat.ai_service import generate_ai_response
from src.utils.logger import get_logger
from src.utils.http import get_json_safely

logger = get_logger(__name__)
db = firestore.client()

def handle_message(req):
    """ユーザーメッセージの処理"""
    try:
        data = get_json_safely(req)
        user_id = req.user['uid']
        
        session_id = data.get('sessionId')
        content = data.get('content')
        message_type = data.get('type', 'text')
        file_url = data.get('fileUrl')
        file_name = data.get('fileName')
        
        # セッション存在確認
        session_ref = db.collection('sessions').document(session_id)
        session_doc = session_ref.get()
        
        if not session_doc.exists:
            return jsonify({
                'success': False,
                'error': {
                    'code': 'SESSION_NOT_FOUND',
                    'message': 'セッションが見つかりません'
                },
                'timestamp': firestore.SERVER_TIMESTAMP
            }), 404
            
        # ユーザー権限チェック
        session_data = session_doc.to_dict()
        if session_data['userId'] != user_id:
            return jsonify({
                'success': False,
                'error': {
                    'code': 'PERMISSION_DENIED',
                    'message': 'このセッションへのアクセス権限がありません'
                },
                'timestamp': firestore.SERVER_TIMESTAMP
            }), 403
        
        # メッセージをFirestoreに保存
        message_ref = db.collection('sessions').document(session_id) \
                       .collection('messages').document()
        
        message_data = {
            'id': message_ref.id,
            'sessionId': session_id,
            'sender': 'user',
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
        session_ref.update({
            'lastActivityAt': firestore.SERVER_TIMESTAMP,
            'status': 'in_progress'
        })
        
        logger.info(f"メッセージ保存完了: セッション={session_id}, タイプ={message_type}")
        
        return jsonify({
            'success': True,
            'data': {
                'messageId': message_ref.id,
                'sessionId': session_id,
                'sender': 'user',
                'content': content,
                'type': message_type,
                'timestamp': __import__('datetime').datetime.utcnow().isoformat() + 'Z'
            },
            'timestamp': __import__('datetime').datetime.utcnow().isoformat() + 'Z'
        })
        
    except Exception as e:
        logger.error(f"メッセージ処理エラー: {str(e)}")
        raise e

def handle_ai_response(req):
    """AI応答の生成・処理"""
    try:
        data = get_json_safely(req)
        user_id = req.user['uid']
        
        session_id = data.get('sessionId')
        user_message = data.get('userMessage')
        
        # セッション存在確認
        session_ref = db.collection('sessions').document(session_id)
        session_doc = session_ref.get()
        
        if not session_doc.exists:
            return jsonify({
                'success': False,
                'error': {
                    'code': 'SESSION_NOT_FOUND',
                    'message': 'セッションが見つかりません'
                },
                'timestamp': firestore.SERVER_TIMESTAMP
            }), 404
            
        # ユーザー権限チェック
        session_data = session_doc.to_dict()
        if session_data['userId'] != user_id:
            return jsonify({
                'success': False,
                'error': {
                    'code': 'PERMISSION_DENIED',
                    'message': 'このセッションへのアクセス権限がありません'
                },
                'timestamp': firestore.SERVER_TIMESTAMP
            }), 403
        
        # 会話履歴を取得
        messages_ref = db.collection('sessions').document(session_id) \
                        .collection('messages') \
                        .order_by('timestamp', direction=firestore.Query.ASCENDING) \
                        .limit(20)
        messages_docs = messages_ref.get()
        
        conversation_history = []
        for msg_doc in messages_docs:
            msg_data = msg_doc.to_dict()
            conversation_history.append({
                'role': 'user' if msg_data['sender'] == 'user' else 'assistant',
                'content': msg_data['content']
            })
        
        # AI応答を生成
        ai_response = generate_ai_response(user_message, conversation_history, session_data['scenarioId'])
        
        # AI応答をFirestoreに保存
        ai_message_ref = db.collection('sessions').document(session_id) \
                          .collection('messages').document()
        
        ai_message_data = {
            'id': ai_message_ref.id,
            'sessionId': session_id,
            'sender': 'ai',
            'content': ai_response,
            'type': 'text',
            'timestamp': firestore.SERVER_TIMESTAMP
        }
        
        ai_message_ref.set(ai_message_data)
        
        # セッション更新
        session_ref.update({
            'lastActivityAt': firestore.SERVER_TIMESTAMP
        })
        
        logger.info(f"AI応答生成完了: セッション={session_id}")
        
        return jsonify({
            'success': True,
            'data': {
                'messageId': ai_message_ref.id,
                'sessionId': session_id,
                'sender': 'ai',
                'content': ai_response,
                'type': 'text',
                'timestamp': __import__('datetime').datetime.utcnow().isoformat() + 'Z'
            },
            'timestamp': __import__('datetime').datetime.utcnow().isoformat() + 'Z'
        })
        
    except Exception as e:
        logger.error(f"AI応答処理エラー: {str(e)}")
        raise e
