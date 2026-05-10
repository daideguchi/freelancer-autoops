#!/usr/bin/env python3
"""
Google Sheets APIでスプレッドシートを作成
"""

import os
import pickle
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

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

def create_spreadsheet(title):
    """
    Google Sheets APIでスプレッドシートを作成
    """
    # OAuth認証
    credentials = get_credentials()
    service = build('sheets', 'v4', credentials=credentials)
    
    # スプレッドシート作成
    spreadsheet_body = {
        'properties': {
            'title': title
        },
        'sheets': [
            {
                'properties': {
                    'title': 'Bid一覧'
                }
            }
        ]
    }
    
    try:
        spreadsheet = service.spreadsheets().create(body=spreadsheet_body).execute()
        spreadsheet_id = spreadsheet['spreadsheetId']
        print(f"✅ スプレッドシート作成成功: {spreadsheet_id}")
        print(f"🔗 URL: https://docs.google.com/spreadsheets/d/{spreadsheet_id}")
        return spreadsheet_id
    except HttpError as error:
        print(f"❌ スプレッドシート作成失敗: {error}")
        return None

def add_headers(spreadsheet_id):
    """
    スプレッドシートにヘッダー行を追加
    """
    # OAuth認証
    credentials = get_credentials()
    service = build('sheets', 'v4', credentials=credentials)
    
    headers = [
        "created_at",
        "project_id",
        "bid_id",
        "project_title",
        "project_url",
        "client_name",
        "budget_min",
        "budget_max",
        "currency",
        "your_bid_amount",
        "delivery_days",
        "proposal_text",
        "ai_score",
        "risk_score",
        "status",
        "last_checked_at",
        "client_reply",
        "next_action",
        "notes"
    ]
    
    body = {
        'values': [headers]
    }
    
    try:
        service.spreadsheets().values().append(
            spreadsheetId=spreadsheet_id,
            range="Bid一覧!A1",
            valueInputOption="RAW",
            body=body
        ).execute()
        print("✅ ヘッダー行追加成功")
    except HttpError as error:
        print(f"❌ ヘッダー行追加失敗: {error}")

if __name__ == '__main__':
    title = "Freelancer Bid管理シート"
    spreadsheet_id = create_spreadsheet(title)
    
    if spreadsheet_id:
        add_headers(spreadsheet_id)
        print(f"\n📝 スプレッドシートID: {spreadsheet_id}")
        print("このIDをfreelancer.envのGOOGLE_SPREADSHEET_IDに設定してください")
