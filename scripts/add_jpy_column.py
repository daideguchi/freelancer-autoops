#!/usr/bin/env python3
"""
スプレッドシートに日本円換算列を追加
"""

import os
import pickle
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from googleapiclient.discovery import build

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

def add_jpy_column():
    """
    日本円換算列を追加
    """
    spreadsheet_id = "1eyB2oCWaOFN1-ttyp2wcRntyZ2ZhN9B9FFA6W2yo-tk"
    
    credentials = get_credentials()
    service = build('sheets', 'v4', credentials=credentials)
    
    # ヘッダーを更新（日本円換算列を追加）
    headers = [
        "作成日時",
        "案件ID",
        "Bid ID",
        "案件タイトル",
        "案件URL",
        "クライアント名",
        "最低予算",
        "最高予算",
        "通貨",
        "あなたのBid額",
        "日本円換算（ざっくり）",
        "納期（日数）",
        "提案文",
        "AIスコア",
        "リスクスコア",
        "ステータス",
        "最終確認日時",
        "クライアント返信",
        "次のアクション",
        "メモ"
    ]
    
    body = {
        'values': [headers]
    }
    
    try:
        service.spreadsheets().values().update(
            spreadsheetId=spreadsheet_id,
            range="Bid一覧!A1:T1",
            valueInputOption="RAW",
            body=body
        ).execute()
        print("✅ 日本円換算列を追加完了")
    except Exception as e:
        print(f"❌ 列追加失敗: {e}")

if __name__ == '__main__':
    add_jpy_column()
