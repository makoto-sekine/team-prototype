import logging
import sys
from datetime import datetime
import json
from typing import Any, Dict

# Try to import Google Cloud Logging; fall back if unavailable
try:
    from google.cloud import logging as cloud_logging  # type: ignore
except Exception:  # ImportError in local/dev without the package
    cloud_logging = None  # type: ignore

# Google Cloud Logging クライアント
cloud_logging_client = None
cloud_handler = None

def setup_logger(name: str = 'team-learning-system') -> logging.Logger:
    """ログシステムの初期化"""
    global cloud_logging_client, cloud_handler
    
    try:
        # Cloud Logging クライアントの初期化（利用可能な場合のみ）
        if not cloud_logging_client and cloud_logging is not None:
            cloud_logging_client = cloud_logging.Client()
            # 環境に応じたデフォルトハンドラを取得（GCE/GKE/GAEなど）
            # ライブラリ側で適切なハンドラを返す
            cloud_handler = getattr(cloud_logging_client, "get_default_handler", None)
            if callable(cloud_handler):
                cloud_handler = cloud_handler()
            else:
                cloud_handler = None
        
        # ロガーの設定
        logger = logging.getLogger(name)
        logger.setLevel(logging.INFO)
        
        # ハンドラーが重複しないようにチェック
        if not logger.handlers:
            # Cloud Logging ハンドラー（利用可能時のみ）
            if cloud_handler is not None:
                logger.addHandler(cloud_handler)
            
            # コンソールハンドラー（ローカル開発用）
            console_handler = logging.StreamHandler(sys.stdout)
            console_handler.setLevel(logging.INFO)
            
            # フォーマッターを設定
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
                datefmt='%Y-%m-%d %H:%M:%S'
            )
            console_handler.setFormatter(formatter)
            logger.addHandler(console_handler)
        
        logger.info("Logger initialized successfully")
        return logger
        
    except Exception as e:
        # Cloud Loggingが利用できない場合のフォールバック
        logger = logging.getLogger(name)
        logger.setLevel(logging.INFO)
        
        if not logger.handlers:
            console_handler = logging.StreamHandler(sys.stdout)
            console_handler.setLevel(logging.INFO)
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            console_handler.setFormatter(formatter)
            logger.addHandler(console_handler)
        
        logger.warning(f"Cloud Logging setup failed, using console only: {str(e)}")
        return logger

def get_logger(name: str = 'team-learning-system') -> logging.Logger:
    """既存のロガーを取得または新規作成"""
    logger = logging.getLogger(name)
    if not logger.handlers:
        return setup_logger(name)
    return logger

def log_structured(logger: logging.Logger, level: str, message: str, **kwargs):
    """構造化ログの出力"""
    try:
        log_data = {
            'timestamp': datetime.utcnow().isoformat() + 'Z',
            'message': message,
            'level': level.upper(),
            **kwargs
        }
        
        if level.upper() == 'DEBUG':
            logger.debug(json.dumps(log_data, ensure_ascii=False))
        elif level.upper() == 'INFO':
            logger.info(json.dumps(log_data, ensure_ascii=False))
        elif level.upper() == 'WARNING':
            logger.warning(json.dumps(log_data, ensure_ascii=False))
        elif level.upper() == 'ERROR':
            logger.error(json.dumps(log_data, ensure_ascii=False))
        elif level.upper() == 'CRITICAL':
            logger.critical(json.dumps(log_data, ensure_ascii=False))
        
    except Exception as e:
        # 構造化ログが失敗した場合のフォールバック
        logger.error(f"Structured log failed: {str(e)}, original message: {message}")

def log_api_request(logger: logging.Logger, method: str, path: str, user_id: str = None, **kwargs):
    """APIリクエストログ"""
    log_structured(
        logger, 
        'info', 
        'API Request',
        request_method=method,
        request_path=path,
        user_id=user_id,
        **kwargs
    )

def log_api_response(logger: logging.Logger, status_code: int, success: bool, **kwargs):
    """APIレスポンスログ"""
    log_structured(
        logger,
        'info',
        'API Response',
        status_code=status_code,
        success=success,
        **kwargs
    )

def log_error(logger: logging.Logger, error: Exception, context: Dict[str, Any] = None):
    """エラーログ（スタックトレース付き）"""
    import traceback
    
    error_data = {
        'error_type': type(error).__name__,
        'error_message': str(error),
        'stack_trace': traceback.format_exc(),
    }
    
    if context:
        error_data.update(context)
    
    log_structured(logger, 'error', 'Exception occurred', **error_data)

def log_performance(logger: logging.Logger, operation: str, duration_ms: float, **kwargs):
    """パフォーマンスログ"""
    log_structured(
        logger,
        'info',
        'Performance Metric',
        operation=operation,
        duration_ms=round(duration_ms, 2),
        **kwargs
    )

def log_security_event(logger: logging.Logger, event_type: str, user_id: str = None, **kwargs):
    """セキュリティイベントログ"""
    log_structured(
        logger,
        'warning',
        'Security Event',
        event_type=event_type,
        user_id=user_id,
        **kwargs
    )

def log_business_event(logger: logging.Logger, event_type: str, user_id: str = None, **kwargs):
    """ビジネスイベントログ"""
    log_structured(
        logger,
        'info',
        'Business Event',
        event_type=event_type,
        user_id=user_id,
        **kwargs
    )

# 使用例を示すためのデコレーター
def log_function_call(logger: logging.Logger = None):
    """関数呼び出しをログに記録するデコレーター"""
    def decorator(func):
        def wrapper(*args, **kwargs):
            nonlocal logger
            if not logger:
                logger = get_logger()
            
            start_time = datetime.utcnow()
            
            try:
                log_structured(
                    logger,
                    'debug',
                    'Function called',
                    function_name=func.__name__,
                    args_count=len(args),
                    kwargs_keys=list(kwargs.keys())
                )
                
                result = func(*args, **kwargs)
                
                end_time = datetime.utcnow()
                duration_ms = (end_time - start_time).total_seconds() * 1000
                
                log_performance(
                    logger,
                    f'Function {func.__name__}',
                    duration_ms
                )
                
                return result
                
            except Exception as e:
                log_error(logger, e, {'function_name': func.__name__})
                raise
        
        return wrapper
    return decorator

# グローバルロガーインスタンス
_global_logger = None

def get_global_logger():
    """グローバルロガーインスタンスを取得"""
    global _global_logger
    if not _global_logger:
        _global_logger = setup_logger()
    return _global_logger
