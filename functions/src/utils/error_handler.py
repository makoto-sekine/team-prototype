from flask import jsonify
import traceback
import firebase_admin
from firebase_admin import firestore
from src.utils.logger import get_logger
from datetime import datetime

logger = get_logger(__name__)

def handle_error(exception: Exception, error_code: str = 'INTERNAL_ERROR', status_code: int = 500):
    """共通エラーハンドラー"""
    try:
        error_message = str(exception)
        stack_trace = traceback.format_exc()
        
        # エラーログを出力
        logger.error(f"エラー発生: {error_code}")
        logger.error(f"エラーメッセージ: {error_message}")
        logger.error(f"スタックトレース: {stack_trace}")
        
        # ユーザーフレンドリーなエラーメッセージに変換
        user_message = get_user_friendly_message(error_code, error_message)
        
        return jsonify({
            'success': False,
            'error': {
                'code': error_code,
                'message': user_message
            },
            'timestamp': datetime.utcnow().isoformat() + 'Z'
        }), status_code
        
    except Exception as e:
        # エラーハンドラー自体でエラーが発生した場合のフォールバック
        logger.critical(f"エラーハンドラーでエラー: {str(e)}")
        return jsonify({
            'success': False,
            'error': {
                'code': 'CRITICAL_ERROR',
                'message': '重大なエラーが発生しました。システム管理者に連絡してください。'
            },
            'timestamp': datetime.utcnow().isoformat() + 'Z'
        }), 500

def get_user_friendly_message(error_code: str, original_message: str) -> str:
    """ユーザーフレンドリーなエラーメッセージを生成"""
    error_messages = {
        # 認証関連
        'AUTH_REQUIRED': '認証が必要です。サインインしてください。',
        'AUTH_INVALID_TOKEN': '認証情報が無効です。再度サインインしてください。',
        'AUTH_TOKEN_EXPIRED': 'セッションの有効期限が切れました。再度サインインしてください。',
        'PERMISSION_DENIED': 'この操作を実行する権限がありません。',
        
        # ユーザー関連
        'USER_CREATION_FAILED': 'ユーザー情報の作成に失敗しました。',
        'USER_NOT_FOUND': 'ユーザーが見つかりません。',
        
        # セッション関連
        'SESSION_NOT_FOUND': 'セッションが見つかりません。新しいセッションを開始してください。',
        'SESSION_CREATION_FAILED': 'セッションの作成に失敗しました。',
        'ACTIVE_SESSION_EXISTS': '既にアクティブなセッションがあります。',
        
        # メッセージ・チャット関連
        'MESSAGE_SEND_FAILED': 'メッセージの送信に失敗しました。',
        'AI_RESPONSE_FAILED': 'AI応答の生成に失敗しました。しばらく時間をおいて再試行してください。',
        'AI_SERVICE_ERROR': 'AIサービスで一時的な問題が発生しています。',
        
        # ファイル関連
        'FILE_UPLOAD_FAILED': 'ファイルのアップロードに失敗しました。',
        'FILE_TOO_LARGE': 'ファイルサイズが大きすぎます。10MB以下のファイルをアップロードしてください。',
        'INVALID_FILE_TYPE': '対応していないファイル形式です。',
        'FILE_NOT_ACCESSIBLE': 'ファイルにアクセスできません。',
        'FILE_VALIDATION_FAILED': 'ファイルの検証に失敗しました。',
        'DOWNLOAD_LINK_FAILED': 'ダウンロードリンクの生成に失敗しました。',
        
        # シナリオ関連
        'SCENARIO_NOT_FOUND': 'シナリオが見つかりません。',
        'SCENARIOS_FETCH_FAILED': 'シナリオ一覧の取得に失敗しました。',
        'SCENARIO_FETCH_FAILED': 'シナリオの詳細取得に失敗しました。',
        
        # リクエスト関連
        'INVALID_REQUEST': 'リクエストの形式が正しくありません。',
        'MISSING_PARAMETERS': '必要なパラメータが不足しています。',
        'RATE_LIMIT_EXCEEDED': 'リクエスト数が制限を超えました。しばらく時間をおいて再試行してください。',
        
        # 一般的なエラー
        'INTERNAL_ERROR': 'システム内部でエラーが発生しました。しばらく時間をおいて再試行してください。',
        'DATABASE_ERROR': 'データベースの処理中にエラーが発生しました。',
        'EXTERNAL_SERVICE_ERROR': '外部サービスとの通信中にエラーが発生しました。',
    }
    
    return error_messages.get(error_code, f'予期しないエラーが発生しました: {original_message}')

class APIError(Exception):
    """カスタムAPIエラークラス"""
    def __init__(self, code: str, message: str, status_code: int = 400):
        self.code = code
        self.message = message
        self.status_code = status_code
        super().__init__(message)

def validate_request_data(data: dict, required_fields: list) -> None:
    """リクエストデータのバリデーション"""
    if not data:
        raise APIError('INVALID_REQUEST', 'リクエストボディが空です')
    
    missing_fields = []
    for field in required_fields:
        if field not in data or data[field] is None:
            missing_fields.append(field)
    
    if missing_fields:
        raise APIError(
            'MISSING_PARAMETERS', 
            f'必要なパラメータが不足しています: {", ".join(missing_fields)}'
        )

def validate_file_data(file, max_size: int = 10 * 1024 * 1024) -> None:
    """ファイルデータのバリデーション"""
    if not file:
        raise APIError('NO_FILE_PROVIDED', 'ファイルが提供されていません')
    
    if file.filename == '':
        raise APIError('NO_FILE_SELECTED', 'ファイルが選択されていません')
    
    # ファイルサイズチェック
    file.seek(0, 2)  # ファイルの末尾に移動
    file_size = file.tell()
    file.seek(0)  # ファイルの先頭に戻る
    
    if file_size > max_size:
        raise APIError(
            'FILE_TOO_LARGE', 
            f'ファイルサイズが大きすぎます。最大サイズ: {max_size // (1024*1024)}MB'
        )

def log_request_info(request, user_id: str = None):
    """リクエスト情報のログ出力"""
    try:
        logger.info(f"リクエスト: {request.method} {request.path}")
        if user_id:
            logger.info(f"ユーザー: {user_id}")
        if request.args:
            logger.info(f"クエリパラメータ: {dict(request.args)}")
    except Exception as e:
        logger.warning(f"リクエスト情報ログ出力エラー: {str(e)}")

def log_response_info(response_data: dict):
    """レスポンス情報のログ出力"""
    try:
        success = response_data.get('success', False)
        if success:
            logger.info("レスポンス: 成功")
        else:
            error_code = response_data.get('error', {}).get('code', 'UNKNOWN')
            logger.info(f"レスポンス: エラー - {error_code}")
    except Exception as e:
        logger.warning(f"レスポンス情報ログ出力エラー: {str(e)}")
