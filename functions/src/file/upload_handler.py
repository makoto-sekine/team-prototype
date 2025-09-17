import os
from flask import request, jsonify
from werkzeug.utils import secure_filename
import firebase_admin
from firebase_admin import firestore, storage
from src.utils.logger import get_logger
import uuid
from datetime import datetime

logger = get_logger(__name__)
db = firestore.client()
bucket = storage.bucket()

# 許可するファイル形式
ALLOWED_EXTENSIONS = {'.js', '.py', '.zip', '.txt', '.md', '.json', '.html', '.css'}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB

def allowed_file(filename: str) -> bool:
    """ファイル形式をチェック"""
    return any(filename.lower().endswith(ext) for ext in ALLOWED_EXTENSIONS)

def handle_upload(req):
    """ファイルアップロードの処理"""
    try:
        user_id = req.user['uid']
        
        # ファイルとセッションIDの取得
        if 'file' not in req.files:
            return jsonify({
                'success': False,
                'error': {
                    'code': 'NO_FILE_PROVIDED',
                    'message': 'ファイルが提供されていません'
                },
                'timestamp': __import__('datetime').datetime.utcnow().isoformat() + 'Z'
            }), 400

        file = req.files['file']
        session_id = req.form.get('sessionId')
        
        if not session_id:
            return jsonify({
                'success': False,
                'error': {
                    'code': 'NO_SESSION_ID',
                    'message': 'セッションIDが必要です'
                },
                'timestamp': __import__('datetime').datetime.utcnow().isoformat() + 'Z'
            }), 400
        
        if file.filename == '':
            return jsonify({
                'success': False,
                'error': {
                    'code': 'NO_FILE_SELECTED',
                    'message': 'ファイルが選択されていません'
                },
                'timestamp': __import__('datetime').datetime.utcnow().isoformat() + 'Z'
            }), 400
        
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
                'timestamp': __import__('datetime').datetime.utcnow().isoformat() + 'Z'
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
                'timestamp': __import__('datetime').datetime.utcnow().isoformat() + 'Z'
            }), 403
        
        # ファイル形式チェック
        if not allowed_file(file.filename):
            return jsonify({
                'success': False,
                'error': {
                    'code': 'INVALID_FILE_TYPE',
                    'message': f'許可されていないファイル形式です。許可形式: {", ".join(ALLOWED_EXTENSIONS)}'
                },
                'timestamp': __import__('datetime').datetime.utcnow().isoformat() + 'Z'
            }), 400
        
        # ファイルサイズチェック
        file.seek(0, os.SEEK_END)
        file_size = file.tell()
        file.seek(0)
        
        if file_size > MAX_FILE_SIZE:
            return jsonify({
                'success': False,
                'error': {
                    'code': 'FILE_TOO_LARGE',
                    'message': f'ファイルサイズが大きすぎます。最大サイズ: {MAX_FILE_SIZE // (1024*1024)}MB'
                },
                'timestamp': __import__('datetime').datetime.utcnow().isoformat() + 'Z'
            }), 400
        
        # ファイル名の安全化
        filename = secure_filename(file.filename)
        unique_filename = f"{uuid.uuid4()}_{filename}"
        
        # Cloud Storageのパス
        blob_path = f"uploads/{user_id}/{session_id}/{unique_filename}"
        blob = bucket.blob(blob_path)
        
        # ファイルをCloud Storageにアップロード
        blob.upload_from_file(
            file,
            content_type=file.content_type or 'application/octet-stream'
        )
        
        # パブリックアクセス可能にする（セキュリティルールで制御）
        blob.make_public()
        
        # ダウンロードURLを取得
        file_url = blob.public_url
        
        # セッションに提出ファイル情報を更新
        session_ref.update({
            'submittedFileUrl': file_url,
            'lastActivityAt': firestore.SERVER_TIMESTAMP
        })
        
        logger.info(f"ファイルアップロード完了: {blob_path}, サイズ: {file_size}bytes")
        
        return jsonify({
            'success': True,
            'data': {
                'fileUrl': file_url,
                'fileName': filename,
                'fileSize': file_size,
                'uploadedAt': __import__('datetime').datetime.utcnow().isoformat() + 'Z'
            },
            'timestamp': __import__('datetime').datetime.utcnow().isoformat() + 'Z'
        })
        
    except Exception as e:
        logger.error(f"ファイルアップロードエラー: {str(e)}")
        raise e

def cleanup_temp_files():
    """24時間以上古い一時ファイルを削除"""
    try:
        from datetime import timedelta
        
        cutoff_time = datetime.utcnow() - timedelta(hours=24)
        
        # temp/ フォルダ内の古いファイルを削除
        blobs = bucket.list_blobs(prefix='temp/')
        deleted_count = 0
        
        for blob in blobs:
            if blob.time_created < cutoff_time:
                blob.delete()
                deleted_count += 1
        
        logger.info(f"一時ファイル削除完了: {deleted_count}件")
        
    except Exception as e:
        logger.error(f"一時ファイル削除エラー: {str(e)}")
