#!/usr/bin/env python3
"""
Freelancer Bid Tracker
Bid送信と同時にスプレッドシートへ記録する
"""

import requests
import json
import os
import pickle
from pathlib import Path
from datetime import datetime
from typing import Dict, Optional
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from googleapiclient.discovery import build

# 設定ファイル読み込み
env_file = Path(__file__).parent.parent / "configs" / "freelancer.env"

def load_env():
    env_vars = {}
    with open(env_file) as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith('#') and '=' in line:
                key, value = line.split('=', 1)
                env_vars[key.strip()] = value.strip()
    return env_vars

def get_credentials():
    """
    OAuth認証情報を取得
    """
    token_path = os.path.join(os.path.dirname(__file__), 'token.pickle')
    
    creds = None
    if os.path.exists(token_path):
        with open(token_path, 'rb') as token:
            creds = pickle.load(token)
    
    if creds and creds.expired and creds.refresh_token:
        creds.refresh(Request())
    
    return creds

class BidTracker:
    def __init__(self, spreadsheet_id: Optional[str] = None):
        self.env = load_env()
        self.token = self.env.get('FREELANCER_OAUTH_TOKEN')
        self.spreadsheet_id = spreadsheet_id or self.env.get('GOOGLE_SPREADSHEET_ID')
        
    def place_bid(self, project_id: int, bid_amount: float, delivery_days: int, 
                  proposal_text: str, ai_score: float, risk_score: float) -> Dict:
        """
        Freelancer APIでBid送信し、結果を返す
        """
        headers = {
            'Authorization': f'Bearer {self.token}',
            'Content-Type': 'application/json'
        }
        
        bid_data = {
            'project_id': project_id,
            'bidder_id': 64428099,  # deguchi11107のID
            'amount': bid_amount,
            'period': delivery_days,
            'description': proposal_text
        }
        
        # Freelancer APIでBid送信（SDKを使わず直接API呼び出し）
        # 注意: 実際にはFreelancer SDKを使うのが推奨
        url = f"https://www.freelancer.com/api/projects/0.1/projects/{project_id}/bids/"
        
        try:
            response = requests.post(url, headers=headers, json=bid_data)
            
            if response.status_code == 200:
                result = response.json()
                bid_id = result.get('result', {}).get('bid', {}).get('id')
                
                return {
                    'success': True,
                    'bid_id': bid_id,
                    'project_id': project_id,
                    'response': result
                }
            else:
                return {
                    'success': False,
                    'error': response.text,
                    'status_code': response.status_code
                }
                
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def record_bid(self, bid_data: Dict, project_info: Dict) -> bool:
        """
        Bid情報をスプレッドシートへ記録
        """
        if not self.spreadsheet_id:
            print("⚠️ Google Spreadsheet IDが設定されていません")
            return False
        
        # Google Sheets APIで記録
        credentials = get_credentials()
        service = build('sheets', 'v4', credentials=credentials)
        
        row = [
            datetime.now().isoformat(),  # 作成日時
            bid_data.get('project_id'),   # 案件ID
            bid_data.get('bid_id'),       # Bid ID
            project_info.get('title'),    # 案件タイトル
            f"https://www.freelancer.com/projects/{bid_data.get('project_id')}",  # 案件URL
            project_info.get('owner', {}).get('display_name', ''),  # クライアント名
            project_info.get('budget', {}).get('minimum', 0),  # 最低予算
            project_info.get('budget', {}).get('maximum', 0),  # 最高予算
            project_info.get('currency', {}).get('code', 'USD'),  # 通貨
            bid_data.get('amount'),        # あなたのBid額
            "",                            # 日本円換算（関数で自動計算）
            bid_data.get('period'),        # 納期（日数）
            bid_data.get('description'),  # 提案文
            bid_data.get('ai_score', 0),   # AIスコア
            bid_data.get('risk_score', 0), # リスクスコア
            'bid_submitted',              # ステータス
            datetime.now().isoformat(),  # 最終確認日時
            '',                           # クライアント返信
            'wait_client_reply',         # 次のアクション
            ''                            # メモ
        ]
        
        body = {
            'values': [row]
        }
        
        try:
            service.spreadsheets().values().append(
                spreadsheetId=self.spreadsheet_id,
                range="Bid一覧!A1",
                valueInputOption="RAW",
                body=body
            ).execute()
            print(f"✅ スプレッドシートへ記録完了: project_id={bid_data.get('project_id')}")
            return True
        except Exception as e:
            print(f"❌ スプレッドシート記録失敗: {e}")
            return False
    
    def place_and_record_bid(self, project_id: int, bid_amount: float, 
                              delivery_days: int, proposal_text: str,
                              ai_score: float, risk_score: float) -> Dict:
        """
        Bid送信と同時にスプレッドシートへ記録
        """
        # 1. 案件情報取得
        project_info = self.get_project_info(project_id)
        
        # 2. Bid送信
        bid_result = self.place_bid(project_id, bid_amount, delivery_days, 
                                     proposal_text, ai_score, risk_score)
        
        if bid_result['success']:
            # 3. スプレッドシートへ記録
            self.record_bid(bid_result, project_info)
            
            return {
                'success': True,
                'message': f'Bid送信完了: project_id={project_id}, bid_id={bid_result["bid_id"]}',
                'bid_id': bid_result['bid_id']
            }
        else:
            return {
                'success': False,
                'message': f'Bid送信失敗: {bid_result["error"]}',
                'error': bid_result['error']
            }
    
    def get_project_info(self, project_id: int) -> Dict:
        """
        案件情報を取得
        """
        headers = {
            'Authorization': f'Bearer {self.token}'
        }
        
        url = f"https://www.freelancer.com/api/projects/0.1/projects/{project_id}/"
        
        try:
            response = requests.get(url, headers=headers)
            
            if response.status_code == 200:
                data = response.json()
                return data.get('result', {})
            else:
                return {}
                
        except Exception as e:
            print(f"❌ 案件情報取得エラー: {e}")
            return {}

if __name__ == '__main__':
    # テスト用
    tracker = BidTracker()
    
    # テストBid（実際には送信しない）
    print("🧪 Bid Trackerテスト")
    print(f"トークン: {tracker.token[:20]}...")
    print(f"スプレッドシートID: {tracker.spreadsheet_id}")
