from flask import jsonify
from firebase_admin import firestore
from src.utils.http import get_json_safely
from urllib.parse import urlparse
from datetime import datetime, timedelta
from src.utils.logger import get_logger

logger = get_logger(__name__)

def handle_download_link(req):
    """シナリオの課題ファイルのダウンロードリンクを返す"""
    try:
        data = get_json_safely(req)
        scenario_id = data.get('scenarioId')

        if not scenario_id:
            return jsonify({
                'success': False,
                'error': {
                    'code': 'MISSING_PARAMETERS',
                    'message': 'scenarioId が必要です'
                },
                'timestamp': __import__('datetime').datetime.utcnow().isoformat() + 'Z'
            }), 400

        db = firestore.client()
        scenario_ref = db.collection('scenarios').document(scenario_id)
        doc = scenario_ref.get()

        if not doc.exists:
            return jsonify({
                'success': False,
                'error': {
                    'code': 'SCENARIO_NOT_FOUND',
                    'message': 'シナリオが見つかりません'
                },
                'timestamp': __import__('datetime').datetime.utcnow().isoformat() + 'Z'
            }), 404

        scenario = doc.to_dict()
        download_url = scenario.get('downloadFileUrl') or ''

        if not download_url:
            logger.warning(f"downloadFileUrl 未設定: scenario={scenario_id}")
            return jsonify({
                'success': False,
                'error': {
                    'code': 'DOWNLOAD_LINK_FAILED',
                    'message': 'このシナリオのダウンロードリンクが設定されていません'
                },
                'timestamp': firestore.SERVER_TIMESTAMP
            }), 400

        # ファイル名の推定
        parsed = urlparse(download_url)
        path_name = (parsed.path.rsplit('/', 1)[-1] or '').strip()
        file_name = path_name or f"{scenario_id}.zip"

        # 有効期限（便宜的に現在時刻+1時間を返却、実際の公開URLなら無視可）
        expires_at = (datetime.utcnow() + timedelta(hours=1)).isoformat() + 'Z'

        logger.info(f"ダウンロードリンク返却: scenario={scenario_id}, file={file_name}")

        return jsonify({
            'success': True,
            'data': {
                'downloadUrl': download_url,
                'expiresAt': expires_at,
                'fileName': file_name,
            },
            'timestamp': __import__('datetime').datetime.utcnow().isoformat() + 'Z'
        })

    except Exception as e:
        logger.error(f"ダウンロードリンク生成エラー: {str(e)}")
        return jsonify({
            'success': False,
            'error': {
                'code': 'DOWNLOAD_LINK_FAILED',
                'message': 'ダウンロードリンクの生成に失敗しました。'
            },
            'timestamp': __import__('datetime').datetime.utcnow().isoformat() + 'Z'
        }), 500
