from firebase_admin import firestore
from src.utils.logger import get_logger
from typing import List, Dict, Optional

logger = get_logger(__name__)
db = firestore.client()

def get_scenarios() -> List[Dict]:
    """有効なシナリオ一覧を取得"""
    try:
        scenarios_ref = db.collection('scenarios') \
                        .where('isActive', '==', True) \
                        .order_by('createdAt', direction=firestore.Query.ASCENDING)
        
        scenarios_docs = scenarios_ref.get()
        
        scenarios = []
        for doc in scenarios_docs:
            scenario_data = doc.to_dict()
            scenarios.append({
                'id': scenario_data['id'],
                'title': scenario_data['title'],
                'description': scenario_data['description'],
                'difficulty': scenario_data['difficulty'],
                'isActive': scenario_data['isActive']
            })
        
        logger.info(f"シナリオ取得完了: {len(scenarios)}件")
        return scenarios
        
    except Exception as e:
        logger.error(f"シナリオ一覧取得エラー: {str(e)}")
        return []

def get_scenario(scenario_id: str) -> Optional[Dict]:
    """特定のシナリオの詳細を取得"""
    try:
        scenario_ref = db.collection('scenarios').document(scenario_id)
        scenario_doc = scenario_ref.get()
        
        if not scenario_doc.exists:
            return None
        
        scenario_data = scenario_doc.to_dict()
        
        logger.info(f"シナリオ詳細取得完了: {scenario_id}")
        return scenario_data
        
    except Exception as e:
        logger.error(f"シナリオ詳細取得エラー: {str(e)}")
        return None

def create_default_scenarios():
    """デフォルトシナリオの作成"""
    try:
        scenarios = [
            {
                'id': 'bug-fix-01',
                'title': 'バグ修正チャレンジ',
                'description': 'JavaScriptのコードに含まれるバグを見つけて修正してください。',
                'difficulty': 'beginner',
                'downloadFileUrl': '',
                'requirements': [
                    '関数の戻り値を正しく設定する',
                    'エラーハンドリングを追加する',
                    'コメントで修正箇所を明記する'
                ],
                'checkPoints': [
                    '構文エラーがないか',
                    '期待される動作をするか',
                    'コードの可読性は良いか'
                ],
                'isActive': True,
                'createdAt': firestore.SERVER_TIMESTAMP
            },
            {
                'id': 'feature-add-01',
                'title': '新機能追加チャレンジ',
                'description': 'Pythonアプリケーションに新しい機能を追加してください。',
                'difficulty': 'intermediate',
                'downloadFileUrl': '',
                'requirements': [
                    '指定された機能を実装する',
                    '既存のコードスタイルに合わせる',
                    'テストケースを追加する'
                ],
                'checkPoints': [
                    '新機能が正しく動作するか',
                    'コードの品質は適切か',
                    'ドキュメントは更新されているか'
                ],
                'isActive': True,
                'createdAt': firestore.SERVER_TIMESTAMP
            }
        ]
        
        batch = db.batch()
        
        for scenario in scenarios:
            scenario_ref = db.collection('scenarios').document(scenario['id'])
            
            # 既存のシナリオがある場合はスキップ
            if scenario_ref.get().exists:
                logger.info(f"シナリオ既存: {scenario['id']}")
                continue
            
            batch.set(scenario_ref, scenario)
            logger.info(f"シナリオ作成予定: {scenario['id']}")
        
        batch.commit()
        logger.info("デフォルトシナリオ作成完了")
        
    except Exception as e:
        logger.error(f"デフォルトシナリオ作成エラー: {str(e)}")

def update_scenario_status(scenario_id: str, is_active: bool) -> bool:
    """シナリオの有効/無効を切り替え"""
    try:
        scenario_ref = db.collection('scenarios').document(scenario_id)
        scenario_ref.update({
            'isActive': is_active,
            'updatedAt': firestore.SERVER_TIMESTAMP
        })
        
        logger.info(f"シナリオステータス更新: {scenario_id} -> {is_active}")
        return True
        
    except Exception as e:
        logger.error(f"シナリオステータス更新エラー: {str(e)}")
        return False

def get_scenario_statistics() -> Dict:
    """シナリオの統計情報を取得"""
    try:
        # アクティブなシナリオ数
        active_scenarios = db.collection('scenarios') \
                           .where('isActive', '==', True) \
                           .get()
        
        # 全シナリオ数
        total_scenarios = db.collection('scenarios').get()
        
        # 各難易度のシナリオ数
        difficulty_counts = {}
        for doc in active_scenarios:
            scenario_data = doc.to_dict()
            difficulty = scenario_data.get('difficulty', 'unknown')
            difficulty_counts[difficulty] = difficulty_counts.get(difficulty, 0) + 1
        
        statistics = {
            'totalScenarios': len(total_scenarios),
            'activeScenarios': len(active_scenarios),
            'difficultyBreakdown': difficulty_counts
        }
        
        logger.info(f"シナリオ統計取得完了: {statistics}")
        return statistics
        
    except Exception as e:
        logger.error(f"シナリオ統計取得エラー: {str(e)}")
        return {}

def validate_scenario_data(scenario_data: Dict) -> List[str]:
    """シナリオデータのバリデーション"""
    errors = []
    
    required_fields = ['id', 'title', 'description', 'difficulty']
    for field in required_fields:
        if not scenario_data.get(field):
            errors.append(f"必須フィールドが不足: {field}")
    
    valid_difficulties = ['beginner', 'intermediate', 'advanced']
    if scenario_data.get('difficulty') not in valid_difficulties:
        errors.append(f"無効な難易度: {scenario_data.get('difficulty')}")
    
    if not isinstance(scenario_data.get('requirements', []), list):
        errors.append("requirements は配列である必要があります")
    
    if not isinstance(scenario_data.get('checkPoints', []), list):
        errors.append("checkPoints は配列である必要があります")
    
    return errors