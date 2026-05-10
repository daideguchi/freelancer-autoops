#!/usr/bin/env python3
"""
Freelancer API テストスクリプト
Personal Access Tokenを使って基本的なAPI動作を確認
"""

import requests
import json
import os
from pathlib import Path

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

def test_api():
    env = load_env()
    token = env.get('FREELANCER_OAUTH_TOKEN')
    
    if not token or token == 'your_oauth_token_here':
        print("❌ Personal Access Tokenが設定されていません")
        return False
    
    headers = {
        'Authorization': f'Bearer {token}'
    }
    
    # アクティブ案件取得テスト
    url = "https://www.freelancer.com/api/projects/0.1/projects/active/"
    params = {'limit': 10}
    
    print(f"🔍 APIリクエスト: {url}")
    print(f"🔑 トークン: {token[:20]}...")
    
    try:
        response = requests.get(url, headers=headers, params=params)
        print(f"📡 ステータスコード: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ APIテスト成功！")
            
            result = data.get('result', {})
            projects = result.get('projects', [])
            total_count = result.get('total_count', 0)
            
            print(f"� アクティブ案件総数: {total_count}")
            print(f"📝 取得案件数: {len(projects)}")
            
            # 最初の3件を表示
            for i, project in enumerate(projects[:3], 1):
                title = project.get('title', 'N/A')
                budget = project.get('budget', {})
                currency = budget.get('currency', {}).get('code', 'N/A')
                min_budget = budget.get('minimum', 0)
                max_budget = budget.get('maximum', 0)
                bid_count = project.get('bid_stats', {}).get('bid_count', 0)
                
                print(f"\n案件 {i}:")
                print(f"  タイトル: {title}")
                print(f"  予算: {currency} {min_budget} - {max_budget}")
                print(f"  Bid数: {bid_count}")
            
            return True
        else:
            print(f"❌ APIエラー: {response.status_code}")
            print(f"メッセージ: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ エラー: {e}")
        return False

if __name__ == '__main__':
    test_api()
