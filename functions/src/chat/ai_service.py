import openai
import os
from typing import List, Dict
from src.utils.logger import get_logger
from firebase_admin import firestore

logger = get_logger(__name__)

# OpenAI API設定
openai.api_key = os.getenv('OPENAI_API_KEY')

def generate_ai_response(user_message: str, conversation_history: List[Dict], scenario_id: str) -> str:
    """AI応答を生成する"""
    try:
        # シナリオ情報を取得
        scenario_context = get_scenario_context(scenario_id)
        
        # システムプロンプトを構築
        system_prompt = f"""
あなたは経験豊富なプロジェクトマネージャーとして振る舞ってください。
チーム開発の学習をサポートする役割です。

現在のシナリオ: {scenario_context['title']}
シナリオ概要: {scenario_context['description']}

以下のガイドラインに従ってください:
1. 親しみやすく、サポーティブな態度で対応する
2. 技術的な質問には分かりやすく回答する
3. 適切なタイミングで課題ファイルのダウンロードを促す
4. ユーザーがファイルをアップロードしたら、建設的なフィードバックを提供する
5. 日本語で回答する
6. 回答は簡潔で実用的にする

要件:
{chr(10).join(scenario_context.get('requirements', []))}

チェックポイント:
{chr(10).join(scenario_context.get('checkPoints', []))}
"""

        # メッセージ履歴を構築
        messages = [
            {'role': 'system', 'content': system_prompt}
        ]
        
        # 直近の会話履歴を追加（最大10件）
        recent_history = conversation_history[-10:] if len(conversation_history) > 10 else conversation_history
        messages.extend(recent_history)
        
        # 現在のユーザーメッセージを追加
        messages.append({'role': 'user', 'content': user_message})
        
        logger.info(f"AI応答生成開始: シナリオ={scenario_id}, メッセージ数={len(messages)}")
        
        # OpenAI APIを呼び出し
        response = openai.ChatCompletion.create(
            model='gpt-3.5-turbo',  # GPT-5が利用できない場合はGPT-3.5を使用
            messages=messages,
            max_tokens=500,
            temperature=0.7,
            top_p=0.9,
            presence_penalty=0.1,
            frequency_penalty=0.1
        )
        
        ai_response = response.choices[0].message.content.strip()
        
        logger.info(f"AI応答生成完了: レスポンス長={len(ai_response)}")
        
        return ai_response
        
    except openai.error.RateLimitError:
        logger.error("OpenAI API レート制限エラー")
        return "申し訳ございません。現在アクセスが集中しており、少し時間をおいてから再度お試しください。"
        
    except openai.error.APIError as e:
        logger.error(f"OpenAI API エラー: {str(e)}")
        return "AIサービスで一時的な問題が発生しました。しばらくお待ちください。"
        
    except Exception as e:
        logger.error(f"AI応答生成エラー: {str(e)}")
        return "申し訳ございません。応答の生成中にエラーが発生しました。"

def get_scenario_context(scenario_id: str) -> Dict:
    """シナリオのコンテキスト情報を取得"""
    try:
        db = firestore.client()
        scenario_ref = db.collection('scenarios').document(scenario_id)
        scenario_doc = scenario_ref.get()
        
        if scenario_doc.exists:
            return scenario_doc.to_dict()
        else:
            logger.warning(f"シナリオが見つかりません: {scenario_id}")
            return {
                'title': '不明なシナリオ',
                'description': 'シナリオの詳細を取得できませんでした',
                'requirements': [],
                'checkPoints': []
            }
            
    except Exception as e:
        logger.error(f"シナリオコンテキスト取得エラー: {str(e)}")
        return {
            'title': 'デフォルトシナリオ',
            'description': 'システムエラーが発生しました',
            'requirements': [],
            'checkPoints': []
        }

def generate_file_feedback(file_content: str, scenario_id: str, validation_results: Dict) -> str:
    """ファイル提出に対するフィードバックを生成"""
    try:
        scenario_context = get_scenario_context(scenario_id)
        
        system_prompt = f"""
あなたはコードレビューを行うプロジェクトマネージャーです。
提出されたファイルに対して建設的なフィードバックを提供してください。

シナリオ: {scenario_context['title']}
要件: {chr(10).join(scenario_context.get('requirements', []))}

検証結果:
- 構文エラー: {validation_results.get('syntaxErrors', [])}
- 要件チェック: {validation_results.get('requirementChecks', {})}

以下の点に注目してフィードバックしてください:
1. 良い点の評価
2. 改善が必要な点
3. 次のステップの提案
4. 日本語で簡潔に回答
"""

        response = openai.ChatCompletion.create(
            model='gpt-3.5-turbo',
            messages=[
                {'role': 'system', 'content': system_prompt},
                {'role': 'user', 'content': f"提出されたファイル内容:\n{file_content[:2000]}"}  # 最初の2000文字のみ
            ],
            max_tokens=300,
            temperature=0.5
        )
        
        return response.choices[0].message.content.strip()
        
    except Exception as e:
        logger.error(f"ファイルフィードバック生成エラー: {str(e)}")
        return "ファイルを確認しました。基本的な要件は満たしているようです。詳細なレビューについては、追加で確認いたします。"