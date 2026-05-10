# Google Sheets API ノウハウ（Freelancer AutoOps）

**位置**: `/Users/dd/000_AI組織/10_事業記録/事業別/30_Freelancer_AutoOps/docs/03_Google_Sheets_API_ノウハウ.md`
**更新日**: 2026-05-11

---

## 📋 概要

Freelancer AutoOpsプロジェクトでGoogle Sheets APIを使用する際のノウハウ。

---

## 🔐 認証情報の保管場所

### シークレットファイル
- **client_secret.json**: `/Users/dd/000_AI組織/.個人フォルダ/機密/freelancer_google_sheets_client_secret.json`
- **token.pickle**: `/Users/dd/000_AI組織/10_事業記録/事業別/30_Freelancer_AutoOps/scripts/token.pickle`

### 環境変数
- **GOOGLE_SPREADSHEET_ID**: `/Users/dd/000_AI組織/10_事業記録/事業別/30_Freelancer_AutoOps/configs/freelancer.env`

---

## 📝 スプレッドシートへの書き込み方法

### 1. 認証
```python
from scripts.setup_oauth import authenticate

creds = authenticate()
service = build('sheets', 'v4', credentials=creds)
```

### 2. スプレッドシートID取得
```python
import os
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(__file__), '../configs/freelancer.env'))
SPREADSHEET_ID = os.getenv('GOOGLE_SPREADSHEET_ID')
```

### 3. データ追加（append）
```python
from scripts.setup_oauth import authenticate, build

creds = authenticate()
service = build('sheets', 'v4', credentials=creds)

# データを追加
body = {
    'values': [
        ['データ1', 'データ2', 'データ3']
    ]
}

service.spreadsheets().values().append(
    spreadsheetId=SPREADSHEET_ID,
    range='シート1!A:C',
    valueInputOption='USER_ENTERED',
    body=body
).execute()
```

### 4. データ更新（update）
```python
body = {
    'values': [
        ['更新データ1', '更新データ2', '更新データ3']
    ]
}

service.spreadsheets().values().update(
    spreadsheetId=SPREADSHEET_ID,
    range='シート1!A1:C1',
    valueInputOption='USER_ENTERED',
    body=body
).execute()
```

### 5. 関数を追加（batchUpdate）
```python
body = {
    'requests': [
        {
            'updateCells': {
                'rows': [
                    {
                        'values': [
                            {
                                'userEnteredValue': {
                                    'formulaValue': '=A1+B1'
                                }
                            }
                        ]
                    }
                ],
                'fields': 'userEnteredValue',
                'start': {
                    'sheetId': 0,  # 実際のsheetIdを取得する必要あり
                    'rowIndex': 0,
                    'columnIndex': 0
                }
            }
        }
    ]
}

service.spreadsheets().batchUpdate(
    spreadsheetId=SPREADSHEET_ID,
    body=body
).execute()
```

### 6. sheetIdの取得
```python
# スプレッドシートのメタデータを取得
sheet_metadata = service.spreadsheets().get(spreadsheetId=SPREADSHEET_ID).execute()

# sheetIdを取得
sheet_id = None
for sheet in sheet_metadata.get('sheets', []):
    if sheet['properties']['title'] == 'シート名':
        sheet_id = sheet['properties']['sheetId']
        break
```

---

## 📊 日本円換算の関数

### 関数の例
```
=IF(J2="USD", K2*150, IF(J2="EUR", K2*165, IF(J2="GBP", K2*190, IF(J2="INR", K2*1.8, IF(J2="AUD", K2*100, IF(J2="CAD", K2*110, IF(J2="SGD", K2*110, IF(J2="HKD", K2*19, K2*150))))))))
```

### 関数の追加方法
```python
body = {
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
                'start': {
                    'sheetId': sheet_id,
                    'rowIndex': 1,  # 2行目（0-indexed）
                    'columnIndex': 10  # L列（0-indexed）
                }
            }
        }
    ]
}

service.spreadsheets().batchUpdate(
    spreadsheetId=SPREADSHEET_ID,
    body=body
).execute()
```

---

## 🔄 関数を下の行にコピー

### batchUpdateでコピー
```python
body = {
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
                    'endRowIndex': 102,  # 100行分
                    'startColumnIndex': 10,
                    'endColumnIndex': 11
                },
                'pasteType': 'PASTE_FORMULA'
            }
        }
    ]
}

service.spreadsheets().batchUpdate(
    spreadsheetId=SPREADSHEET_ID,
    body=body
).execute()
```

---

## ⚠️ 注意点

1. **sheetIdは動的に取得**: スプレッドシートのメタデータから取得する必要がある
2. **関数はUSER_ENTEREDで追加**: `valueInputOption='USER_ENTERED'` を使用
3. **トークンの有効期限**: token.pickleの有効期限が切れたら再認証が必要
4. **シークレットファイルの保管**: client_secret.jsonは機密フォルダに保管

---

## 🔗 関連ファイル

- `scripts/setup_oauth.py`: OAuth認証フロー
- `scripts/bid_tracker.py`: Bid Tracker（スプレッドシート連携）
- `configs/freelancer.env`: 環境変数（GOOGLE_SPREADSHEET_ID）
