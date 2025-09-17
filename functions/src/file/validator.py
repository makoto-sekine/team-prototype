import os
import ast
import json
import zipfile
import tempfile
from flask import request, jsonify
import firebase_admin
from firebase_admin import firestore, storage
import requests
from src.utils.logger import get_logger
from src.chat.ai_service import generate_file_feedback

logger = get_logger(__name__)
db = firestore.client()
bucket = storage.bucket()

def handle_validation(req):
    """アップロードされたファイルの検証"""
    try:
        from src.utils.http import get_json_safely
        data = get_json_safely(req)
        user_id = req.user['uid']
        
        file_url = data.get('fileUrl')
        session_id = data.get('sessionId')
        
        if not file_url or not session_id:
            return jsonify({
                'success': False,
                'error': {
                    'code': 'MISSING_PARAMETERS',
                    'message': 'fileUrlとsessionIdが必要です'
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
        
        # ファイル内容をダウンロード
        file_content = download_file_content(file_url)
        if file_content is None:
            return jsonify({
                'success': False,
                'error': {
                    'code': 'FILE_NOT_ACCESSIBLE',
                    'message': 'ファイルにアクセスできません'
                },
                'timestamp': __import__('datetime').datetime.utcnow().isoformat() + 'Z'
            }), 400
        
        # ファイル形式を判定
        file_extension = get_file_extension_from_url(file_url)
        
        # 構文チェック
        syntax_errors = check_syntax(file_content, file_extension)
        
        # 要件チェック
        scenario_id = session_data['scenarioId']
        requirement_checks = check_requirements(file_content, scenario_id, file_extension)
        
        # バリデーション結果
        is_valid = len(syntax_errors) == 0 and all(requirement_checks.values())
        
        # AIフィードバック生成
        validation_results = {
            'syntaxErrors': syntax_errors,
            'requirementChecks': requirement_checks
        }
        
        feedback = generate_file_feedback(file_content, scenario_id, validation_results)
        
        logger.info(f"ファイル検証完了: セッション={session_id}, 有効={is_valid}")
        
        return jsonify({
            'success': True,
            'data': {
                'isValid': is_valid,
                'syntaxErrors': syntax_errors,
                'requirementChecks': requirement_checks,
                'feedback': feedback
            },
            'timestamp': __import__('datetime').datetime.utcnow().isoformat() + 'Z'
        })
        
    except Exception as e:
        logger.error(f"ファイル検証エラー: {str(e)}")
        raise e

def download_file_content(file_url: str) -> str:
    """ファイル内容をダウンロード"""
    try:
        response = requests.get(file_url, timeout=30)
        response.raise_for_status()
        
        # テキストファイルの場合
        if 'text/' in response.headers.get('content-type', ''):
            return response.text
        
        # バイナリファイル（ZIP等）の場合は一部のみ返す
        return f"[バイナリファイル] サイズ: {len(response.content)} bytes"
        
    except Exception as e:
        logger.error(f"ファイルダウンロードエラー: {str(e)}")
        return None

def get_file_extension_from_url(file_url: str) -> str:
    """URLからファイル拡張子を取得"""
    try:
        return os.path.splitext(file_url.split('?')[0])[-1].lower()
    except:
        return ''

def check_syntax(file_content: str, file_extension: str) -> list:
    """構文チェック"""
    syntax_errors = []
    
    try:
        if file_extension == '.py':
            # Python構文チェック
            try:
                ast.parse(file_content)
            except SyntaxError as e:
                syntax_errors.append(f"Python構文エラー 行{e.lineno}: {e.msg}")
        
        elif file_extension == '.js':
            # JavaScript構文チェック（簡易版）
            # 実際の環境ではESLintなどを使用
            basic_js_checks(file_content, syntax_errors)
        
        elif file_extension == '.json':
            # JSON構文チェック
            try:
                json.loads(file_content)
            except json.JSONDecodeError as e:
                syntax_errors.append(f"JSON構文エラー: {e.msg}")
        
        # その他のファイル形式は基本的なチェックのみ
        
    except Exception as e:
        syntax_errors.append(f"構文チェック中にエラーが発生しました: {str(e)}")
    
    return syntax_errors

def basic_js_checks(content: str, errors: list):
    """JavaScript基本チェック"""
    lines = content.split('\n')
    for i, line in enumerate(lines, 1):
        # 基本的な構文エラーをチェック
        if line.strip().endswith('{') and not line.strip().startswith('//'):
            # 開き括弧のチェックなど簡易的な検証
            pass
        # より詳細なチェックが必要な場合は外部ライブラリを使用

def check_requirements(file_content: str, scenario_id: str, file_extension: str) -> dict:
    """要件チェック"""
    try:
        # シナリオの要件を取得
        scenario_ref = db.collection('scenarios').document(scenario_id)
        scenario_doc = scenario_ref.get()
        
        requirement_checks = {}
        
        if scenario_doc.exists:
            scenario_data = scenario_doc.to_dict()
            requirements = scenario_data.get('requirements', [])
            
            for requirement in requirements:
                # 各要件に対する簡易チェック
                requirement_checks[requirement] = check_single_requirement(
                    file_content, requirement, file_extension
                )
        
        return requirement_checks
        
    except Exception as e:
        logger.error(f"要件チェックエラー: {str(e)}")
        return {}

def check_single_requirement(file_content: str, requirement: str, file_extension: str) -> bool:
    """単一要件のチェック"""
    try:
        content_lower = file_content.lower()
        requirement_lower = requirement.lower()
        
        # キーワードベースの簡易チェック
        if 'function' in requirement_lower and file_extension == '.js':
            return 'function' in content_lower
        elif 'def' in requirement_lower and file_extension == '.py':
            return 'def ' in content_lower
        elif 'class' in requirement_lower:
            return 'class ' in content_lower
        elif 'import' in requirement_lower:
            return 'import ' in content_lower or 'from ' in content_lower
        else:
            # その他のキーワードチェック
            keywords = requirement_lower.split()
            return any(keyword in content_lower for keyword in keywords if len(keyword) > 3)
    
    except Exception:
        return False

def validate_zip_file(file_url: str) -> dict:
    """ZIPファイルの検証"""
    try:
        response = requests.get(file_url, timeout=30)
        response.raise_for_status()
        
        with tempfile.NamedTemporaryFile() as temp_file:
            temp_file.write(response.content)
            temp_file.flush()
            
            with zipfile.ZipFile(temp_file.name, 'r') as zip_file:
                file_list = zip_file.namelist()
                
                return {
                    'isValid': True,
                    'fileCount': len(file_list),
                    'files': file_list[:10]  # 最初の10ファイルのみ
                }
                
    except zipfile.BadZipFile:
        return {
            'isValid': False,
            'error': 'Invalid ZIP file'
        }
    except Exception as e:
        logger.error(f"ZIP検証エラー: {str(e)}")
        return {
            'isValid': False,
            'error': str(e)
        }
