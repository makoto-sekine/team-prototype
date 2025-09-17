import os
import sys
# Avoid writing .pyc/__pycache__ that trigger emulator reloader
sys.dont_write_bytecode = True
os.environ.setdefault('PYTHONDONTWRITEBYTECODE', '1')
from datetime import datetime
from flask import jsonify
import firebase_admin
from firebase_admin import credentials, firestore, auth as admin_auth
from firebase_functions import https_fn, options

# Firebase Admin SDK初期化（他モジュールがFirestore等を使う前に行う）
if not firebase_admin._apps:
    cred = credentials.ApplicationDefault()
    firebase_admin.initialize_app(cred)

# Ensure local 'src' package is importable when run by emulator
sys.path.insert(0, os.path.dirname(__file__))

from src.chat.chat_handler import handle_message, handle_ai_response
from src.file.upload_handler import handle_upload
from src.file.download_handler import handle_download_link
from src.file.validator import handle_validation
from src.scenario.scenario_service import get_scenarios, get_scenario
from src.utils.error_handler import handle_error
from src.utils.logger import setup_logger
from src.utils.http import get_json_safely

# Logger初期化
logger = setup_logger()

# ヘルスチェック
def _now_iso():
    return datetime.utcnow().isoformat() + 'Z'

 

 

# シナリオAPI

# セッションAPI

# JSON セーフ変換（Firestore Timestamp 等を ISO 文字列へ）
def _json_safe(value):
    try:
        from datetime import datetime as _dt
        if isinstance(value, dict):
            return {k: _json_safe(v) for k, v in value.items()}
        if isinstance(value, list):
            return [_json_safe(v) for v in value]
        # Firestore Timestamp 互換: to_datetime を持つ場合
        if hasattr(value, 'to_datetime') and callable(getattr(value, 'to_datetime')):
            dt = value.to_datetime()
            if hasattr(dt, 'isoformat'):
                return (dt.replace(tzinfo=None)).isoformat() + 'Z'
        if hasattr(value, 'isoformat'):
            return (value.replace(tzinfo=None)).isoformat() + 'Z'
        return value
    except Exception:
        return value

def _verify_and_attach_user(req):
    try:
        auth_header = getattr(req, 'headers', {}).get('Authorization') if hasattr(req, 'headers') else None
        if not auth_header or not auth_header.startswith('Bearer '):
            return jsonify({
                'success': False,
                'error': {
                    'code': 'AUTH_REQUIRED',
                    'message': '認証が必要です'
                },
                'timestamp': _now_iso()
            }), 401
        token = auth_header[7:]
        decoded = admin_auth.verify_id_token(token)
        setattr(req, 'user', decoded)
        return None
    except Exception as e:
        logger.error(f"Auth verify error: {e}")
        return jsonify({
            'success': False,
            'error': {
                'code': 'AUTH_ERROR',
                'message': '認証処理でエラーが発生しました'
            },
            'timestamp': _now_iso()
        }), 401

# Individual HTTPS functions (direct, no Flask)
@https_fn.on_request(cors=options.CorsOptions(cors_origins="*", cors_methods=["GET"]))
def api_health(req):
    return jsonify({'success': True, 'data': {'status': 'healthy'}, 'timestamp': _now_iso()})

@https_fn.on_request(cors=options.CorsOptions(cors_origins="*", cors_methods=["POST"]))
def api_auth_register(req):
    try:
        err = _verify_and_attach_user(req)
        if err:
            return err
        data = get_json_safely(req)
        user_id = req.user['uid']
        db = firestore.client()
        db.collection('users').document(user_id).set({
            'uid': user_id,
            'email': data.get('email'),
            'displayName': data.get('displayName'),
            'photoURL': data.get('photoURL'),
            'createdAt': firestore.SERVER_TIMESTAMP,
            'lastLoginAt': firestore.SERVER_TIMESTAMP,
            'currentScenario': None
        }, merge=True)
        return jsonify({'success': True, 'data': {
            'uid': user_id,
            'email': data.get('email'),
            'displayName': data.get('displayName'),
            'photoURL': data.get('photoURL'),
            'createdAt': _now_iso(),
            'lastLoginAt': _now_iso()
        }, 'timestamp': _now_iso()})
    except Exception as e:
        return handle_error(e, 'USER_CREATION_FAILED')

@https_fn.on_request(cors=options.CorsOptions(cors_origins="*", cors_methods=["GET"]))
def api_scenarios(req):
    try:
        err = _verify_and_attach_user(req)
        if err:
            return err
        data = get_scenarios()
        return jsonify({'success': True, 'data': data, 'timestamp': _now_iso()})
    except Exception as e:
        return handle_error(e, 'SCENARIOS_FETCH_FAILED')

@https_fn.on_request(cors=options.CorsOptions(cors_origins="*", cors_methods=["GET"]))
def api_scenario_detail(req):
    try:
        err = _verify_and_attach_user(req)
        if err:
            return err
        parts = getattr(req, 'path', '/').rstrip('/').split('/')
        scenario_id = parts[-1] if len(parts) >= 2 else ''
        sc = get_scenario(scenario_id)
        if not sc:
            return jsonify({'success': False, 'error': {'code': 'SCENARIO_NOT_FOUND', 'message': 'シナリオが見つかりません'}, 'timestamp': _now_iso()}), 404
        return jsonify({'success': True, 'data': sc, 'timestamp': _now_iso()})
    except Exception as e:
        return handle_error(e, 'SCENARIO_FETCH_FAILED')

@https_fn.on_request(cors=options.CorsOptions(cors_origins="*", cors_methods=["POST"]))
def api_sessions_create(req):
    try:
        err = _verify_and_attach_user(req)
        if err:
            return err
        data = get_json_safely(req)
        user_id = req.user['uid']
        scenario_id = data.get('scenarioId')
        if not scenario_id:
            resp = jsonify({'success': False, 'error': {'code': 'MISSING_PARAMETERS', 'message': 'scenarioId が必要です'}, 'timestamp': _now_iso()})
            resp.status_code = 400
            return resp
        db = firestore.client()
        try:
            user_doc = db.collection('users').document(user_id).get()
            if user_doc.exists:
                u = user_doc.to_dict() or {}
                active_session_id = u.get('activeSessionId')
                active_status = u.get('activeSessionStatus')
                if active_session_id and active_status in ('started', 'in_progress'):
                    return jsonify({'success': True, 'data': {
                        'sessionId': active_session_id,
                        'userId': user_id,
                        'scenarioId': u.get('currentScenario'),
                        'status': active_status,
                        'startedAt': _now_iso()
                    }, 'timestamp': _now_iso()})
        except Exception as _e:
            logger.warning(f"Active session check skipped due to error: {_e}")
        session_ref = db.collection('sessions').document()
        session_ref.set({
            'id': session_ref.id,
            'userId': user_id,
            'scenarioId': scenario_id,
            'status': 'started',
            'startedAt': firestore.SERVER_TIMESTAMP,
            'lastActivityAt': firestore.SERVER_TIMESTAMP
        })
        db.collection('users').document(user_id).set({
            'currentScenario': scenario_id,
            'activeSessionId': session_ref.id,
            'activeSessionStatus': 'started',
            'lastLoginAt': firestore.SERVER_TIMESTAMP
        }, merge=True)
        return jsonify({'success': True, 'data': {
            'sessionId': session_ref.id,
            'userId': user_id,
            'scenarioId': scenario_id,
            'status': 'started',
            'startedAt': _now_iso()
        }, 'timestamp': _now_iso()})
    except Exception as e:
        return handle_error(e, 'SESSION_CREATION_FAILED')

@https_fn.on_request(cors=options.CorsOptions(cors_origins="*", cors_methods=["GET"]))
def api_sessions_get(req):
    try:
        err = _verify_and_attach_user(req)
        if err:
            return err
        parts = getattr(req, 'path', '/').rstrip('/').split('/')
        session_id = parts[-1] if len(parts) >= 2 else ''
        user_id = req.user['uid']
        db = firestore.client()
        doc = db.collection('sessions').document(session_id).get()
        if not doc.exists:
            return jsonify({'success': False, 'error': {'code': 'SESSION_NOT_FOUND', 'message': 'セッションが見つかりません'}, 'timestamp': _now_iso()}), 404
        data = doc.to_dict() or {}
        if data.get('userId') != user_id:
            return jsonify({'success': False, 'error': {'code': 'PERMISSION_DENIED', 'message': 'このセッションへのアクセス権限がありません'}, 'timestamp': _now_iso()}), 403
        return jsonify({'success': True, 'data': _json_safe(data), 'timestamp': _now_iso()})
    except Exception as e:
        return handle_error(e, 'SESSION_FETCH_FAILED')

@https_fn.on_request(cors=options.CorsOptions(cors_origins="*", cors_methods=["PUT"]))
def api_sessions_complete(req):
    try:
        err = _verify_and_attach_user(req)
        if err:
            return err
        parts = getattr(req, 'path', '/').rstrip('/').split('/')
        session_id = parts[-2] if len(parts) >= 3 else ''
        user_id = req.user['uid']
        db = firestore.client()
        session_ref = db.collection('sessions').document(session_id)
        doc = session_ref.get()
        if not doc.exists:
            return jsonify({'success': False, 'error': {'code': 'SESSION_NOT_FOUND', 'message': 'セッションが見つかりません'}, 'timestamp': _now_iso()}), 404
        data = doc.to_dict() or {}
        if data.get('userId') != user_id:
            return jsonify({'success': False, 'error': {'code': 'PERMISSION_DENIED', 'message': 'このセッションへのアクセス権限がありません'}, 'timestamp': _now_iso()}), 403
        session_ref.update({'status': 'completed', 'completedAt': firestore.SERVER_TIMESTAMP, 'lastActivityAt': firestore.SERVER_TIMESTAMP})
        db.collection('users').document(user_id).set({'activeSessionId': None, 'activeSessionStatus': 'completed'}, merge=True)
        return jsonify({'success': True, 'data': {'sessionId': session_id, 'status': 'completed'}, 'timestamp': _now_iso()})
    except Exception as e:
        return handle_error(e, 'SESSION_COMPLETION_FAILED')

@https_fn.on_request(cors=options.CorsOptions(cors_origins="*", cors_methods=["POST"]))
def api_chat_messages(req):
    err = _verify_and_attach_user(req)
    if err:
        return err
    return handle_message(req)

@https_fn.on_request(cors=options.CorsOptions(cors_origins="*", cors_methods=["POST"]))
def api_chat_ai_response(req):
    err = _verify_and_attach_user(req)
    if err:
        return err
    return handle_ai_response(req)

@https_fn.on_request(cors=options.CorsOptions(cors_origins="*", cors_methods=["POST"]))
def api_files_upload(req):
    err = _verify_and_attach_user(req)
    if err:
        return err
    return handle_upload(req)

@https_fn.on_request(cors=options.CorsOptions(cors_origins="*", cors_methods=["POST"]))
def api_files_validate(req):
    err = _verify_and_attach_user(req)
    if err:
        return err
    return handle_validation(req)

@https_fn.on_request(cors=options.CorsOptions(cors_origins="*", cors_methods=["POST"]))
def api_files_download_link(req):
    err = _verify_and_attach_user(req)
    if err:
        return err
    return handle_download_link(req)
 

# チャットAPI / ファイルAPI は https_fn ハンドラーに統一済み
