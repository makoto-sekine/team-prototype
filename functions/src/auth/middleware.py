from functools import wraps
from flask import request, jsonify
import firebase_admin
from firebase_admin import auth
from src.utils.logger import get_logger

logger = get_logger(__name__)

def require_auth(f):
    """認証が必要なエンドポイントをデコレート"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        try:
            # Authorizationヘッダーからトークンを取得
            auth_header = request.headers.get('Authorization')
            if not auth_header:
                return jsonify({
                    'success': False,
                    'error': {
                        'code': 'AUTH_REQUIRED',
                        'message': '認証が必要です'
                    },
                    'timestamp': firebase_admin.firestore.SERVER_TIMESTAMP
                }), 401

            # Bearer トークンを抽出
            if not auth_header.startswith('Bearer '):
                return jsonify({
                    'success': False,
                    'error': {
                        'code': 'AUTH_INVALID_FORMAT',
                        'message': '認証ヘッダーの形式が正しくありません'
                    },
                    'timestamp': firebase_admin.firestore.SERVER_TIMESTAMP
                }), 401

            token = auth_header[7:]  # "Bearer " を除去

            # Firebase ID Tokenを検証
            decoded_token = auth.verify_id_token(token)
            
            # ユーザー情報をrequestオブジェクトに追加
            request.user = decoded_token
            
            logger.info(f"認証成功: ユーザーID={decoded_token['uid']}")
            
            return f(*args, **kwargs)
            
        except auth.ExpiredIdTokenError:
            logger.warning("期限切れトークン")
            return jsonify({
                'success': False,
                'error': {
                    'code': 'AUTH_TOKEN_EXPIRED',
                    'message': 'トークンの有効期限が切れています'
                },
                'timestamp': firebase_admin.firestore.SERVER_TIMESTAMP
            }), 401
            
        except auth.RevokedIdTokenError:
            logger.warning("無効化されたトークン")
            return jsonify({
                'success': False,
                'error': {
                    'code': 'AUTH_TOKEN_REVOKED',
                    'message': 'トークンが無効化されています'
                },
                'timestamp': firebase_admin.firestore.SERVER_TIMESTAMP
            }), 401
            
        except auth.InvalidIdTokenError:
            logger.warning("無効なトークン")
            return jsonify({
                'success': False,
                'error': {
                    'code': 'AUTH_INVALID_TOKEN',
                    'message': '無効なトークンです'
                },
                'timestamp': firebase_admin.firestore.SERVER_TIMESTAMP
            }), 401
            
        except Exception as e:
            logger.error(f"認証エラー: {str(e)}")
            return jsonify({
                'success': False,
                'error': {
                    'code': 'AUTH_ERROR',
                    'message': '認証処理でエラーが発生しました'
                },
                'timestamp': firebase_admin.firestore.SERVER_TIMESTAMP
            }), 401

    return decorated_function