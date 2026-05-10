#!/usr/bin/env python3
"""
日本円換算の関数を下の行にコピー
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

def copy_formula_down():
    """
    日本円換算の関数を下の行にコピー
    """
    spreadsheet_id = "1eyB2oCWaOFN1-ttyp2wcRntyZ2ZhN9B9FFA6W2yo-tk"
    
    credentials = get_credentials()
    service = build('sheets', 'v4', credentials=credentials)
    
    # スプレッドシート情報を取得してsheetIdを取得
    spreadsheet = service.spreadsheets().get(spreadsheetId=spreadsheet_id).execute()
    sheet_id = spreadsheet['sheets'][0]['properties']['sheetId']
    
    print(f"Sheet ID: {sheet_id}")
    
    # 関数を下の行にコピー（100行分）
    batch_update = {
        'requests': [
            {
                'copyPaste': {
                    'source': {
                        'sheetId': sheet_id,
                        'startRowIndex': 1,
                        'endRowIndex': 2,
                        'startColumnIndex': 10,
                        'endColumnIndex': 11
                    },
                    'destination': {
                        'sheetId': sheet_id,
                        'startRowIndex': 2,
                        'endRowIndex': 100,
                        'startColumnIndex': 10,
                        'endColumnIndex': 11
                    },
                    'pasteType': 'PASTE_FORMULA'
                }
            }
        ]
    }
    
    try:
        service.spreadsheets().batchUpdate(
            spreadsheetId=spreadsheet_id,
            body=batch_update
        ).execute()
        print("✅ 関数を下の行にコピー完了（100行分）")
    except Exception as e:
        print(f"❌ コピー失敗: {e}")

if __name__ == '__main__':
    copy_formula_down()
