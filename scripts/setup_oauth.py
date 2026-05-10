#!/usr/bin/env python3
"""
Google OAuth認証フロー
"""

import os
import pickle
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

SCOPES = ['https://www.googleapis.com/auth/spreadsheets']

def authenticate():
    """
    OAuth認証フローを実行
    """
    creds = None
    token_path = os.path.join(os.path.dirname(__file__), 'token.pickle')
    secrets_path = '/Users/dd/000_AI組織/.個人フォルダ/機密/freelancer_google_sheets_client_secret.json'
    
    if os.path.exists(token_path):
        with open(token_path, 'rb') as token:
            creds = pickle.load(token)
    
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                secrets_path, SCOPES)
            creds = flow.run_local_server(port=0)
        
        with open(token_path, 'wb') as token:
            pickle.dump(creds, token)
    
    return creds

if __name__ == '__main__':
    print("🔐 OAuth認証フローを開始します...")
    creds = authenticate()
    print("✅ 認証完了")
