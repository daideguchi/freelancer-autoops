#!/usr/bin/env python3
"""
現在の応募案件を削除して正しい日本円換算で再記録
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

def fix_current_bid():
    """
    現在の応募案件を削除して正しい日本円換算で再記録
    """
    spreadsheet_id = "1eyB2oCWaOFN1-ttyp2wcRntyZ2ZhN9B9FFA6W2yo-tk"
    
    # ざっくり為替レート（2026年5月時点）
    exchange_rates = {
        'USD': 150.0,  # 1 USD = 150 JPY
        'EUR': 165.0,  # 1 EUR = 165 JPY
        'GBP': 190.0,  # 1 GBP = 190 JPY
        'INR': 1.8,    # 1 INR = 1.8 JPY
        'AUD': 100.0,  # 1 AUD = 100 JPY
        'CAD': 110.0,  # 1 CAD = 110 JPY
        'SGD': 110.0,  # 1 SGD = 110 JPY
        'HKD': 19.0,   # 1 HKD = 19 JPY
    }
    
    # 現在の応募案件情報
    bid_amount = 1200  # ₹1,200 INR
    currency = 'INR'
    rate = exchange_rates.get(currency, 150.0)
    jpy_amount = int(bid_amount * rate)  # 1,200 * 1.8 = 2,160円
    
    row = [
        "2026-05-10T21:00:00",  # 作成日時
        "",                      # 案件ID (要確認)
        "",                      # Bid ID (要確認)
        "Corporate Site Google, Safari Indexing",  # 案件タイトル
        "",                      # 案件URL (要確認)
        "",                      # クライアント名 (要確認)
        0,                       # 最低予算 (要確認)
        0,                       # 最高予算 (要確認)
        "INR",                   # 通貨
        bid_amount,              # あなたのBid額
        f"¥{jpy_amount:,}",     # 日本円換算（ざっくり）
        3,                       # 納期（日数）
        "I can handle Google indexing via Search Console. Safari itself does not index websites, but once Google indexes the pages, they can appear in Google search results accessed through Safari as well.",  # 提案文
        0,                       # AIスコア
        0,                       # リスクスコア
        "bid_submitted",         # ステータス
        "2026-05-10T21:00:00",  # 最終確認日時
        "",                      # クライアント返信
        "wait_client_reply",     # 次のアクション
        "9 out of 16 proposals, 平均Bid ₹1,639 INR"  # メモ
    ]
    
    credentials = get_credentials()
    service = build('sheets', 'v4', credentials=credentials)
    
    # 2行目を削除（ヘッダーを残して）
    try:
        service.spreadsheets().values().clear(
            spreadsheetId=spreadsheet_id,
            range="Bid一覧!A2:T2"
        ).execute()
        print("✅ 既存レコードを削除完了")
    except Exception as e:
        print(f"❌ レコード削除失敗: {e}")
    
    # 正しい日本円換算で再記録
    body = {
        'values': [row]
    }
    
    try:
        service.spreadsheets().values().append(
            spreadsheetId=spreadsheet_id,
            range="Bid一覧!A1",
            valueInputOption="RAW",
            body=body
        ).execute()
        print("✅ 正しい日本円換算で再記録完了")
    except Exception as e:
        print(f"❌ 再記録失敗: {e}")

if __name__ == '__main__':
    fix_current_bid()
