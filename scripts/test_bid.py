#!/usr/bin/env python3
"""
Bid送信テスト
"""

import sys
sys.path.append('/Users/dd/000_AI組織/10_事業記録/事業別/30_Freelancer_AutoOps/scripts')

from bid_tracker import BidTracker

def test_bid():
    """
    Bid送信テスト
    """
    tracker = BidTracker()
    
    # 簡単そうな案件にBid
    project_id = 40432475  # Fix 403 API POST Issue -- 2
    bid_amount = 50.0  # USD
    delivery_days = 3
    proposal_text = "I can help fix the 403 API POST issue. Please provide more details about the endpoint and the error message."
    ai_score = 7.5
    risk_score = 2.0
    
    result = tracker.place_and_record_bid(
        project_id=project_id,
        bid_amount=bid_amount,
        delivery_days=delivery_days,
        proposal_text=proposal_text,
        ai_score=ai_score,
        risk_score=risk_score
    )
    
    if result['success']:
        print(f"✅ {result['message']}")
    else:
        print(f"❌ {result['message']}")
        print(f"エラー: {result['error']}")

if __name__ == '__main__':
    test_bid()
