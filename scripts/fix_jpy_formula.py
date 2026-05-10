#!/usr/bin/env python3
"""
現在の応募案件の日本円換算を関数に置き換え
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

def fix_jpy_formula():
    """
    現在の応募案件の日本円換算を関数に置き換え
    """
    spreadsheet_id = "1eyB2oCWaOFN1-ttyp2wcRntyZ2ZhN9B9FFA6W2yo-tk"
    
    credentials = get_credentials()
    service = build('sheets', 'v4', credentials=credentials)
    
    # スプレッドシート情報を取得してsheetIdを取得
    spreadsheet = service.spreadsheets().get(spreadsheetId=spreadsheet_id).execute()
    sheet_id = spreadsheet['sheets'][0]['properties']['sheetId']
    
    print(f"Sheet ID: {sheet_id}")
    
    # 日本円換算の関数に置き換え
    batch_update = {
        'requests': [
            {
                'updateCells': {
                    'rows': [
                        {
                            'values': [
                                {
                                    'userEnteredValue': {
                                        'formulaValue': '=IF(J2="USD", K2*150, IF(J2="EUR", K2*165, IF(J2="GBP", K2*190, IF(J2="INR", K2*1.8, IF(J2="AUD", K2*100, IF(J2="CAD", K2*110, IF(J2="SGD", K2*110, IF(J2="HKD", K2*19, K2*150))))))))'
                                    }
                                }
                            ]
                        }
                    ],
                    'fields': 'userEnteredValue',
                    'range': {
                        'sheetId': sheet_id,
                        'startRowIndex': 1,
                        'endRowIndex': 2,
                        'startColumnIndex': 10,
                        'endColumnIndex': 11
                    }
                }
            }
        ]
    }
    
    try:
        service.spreadsheets().batchUpdate(
            spreadsheetId=spreadsheet_id,
            body=batch_update
        ).execute()
        print("✅ 日本円換算を関数に置き換え完了")
    except Exception as e:
        print(f"❌ 置き換え失敗: {e}")

if __name__ == '__main__':
    fix_jpy_formula()
