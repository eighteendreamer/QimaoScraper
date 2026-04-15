from sqlmodel import Session, select
from backend.models.models import (
    AdsPlatformHeat, 
    AdsAuthorReason, 
    AdsCapitalLtv, 
    AdsCapitalFuturePurchasingPower,
    AdsUserAvoidPitfalls,
    AdsUserLayeredRecommendation
)
import random
from datetime import datetime, timedelta

def init_mock_data(session: Session):
    # 检查平台热度表
    has_heat_data = session.exec(select(AdsPlatformHeat)).first()
    
    # 检查避坑表是否有数据
    has_pitfall_data = session.exec(select(AdsUserAvoidPitfalls).where(AdsUserAvoidPitfalls.is_high_heat_low_score == 1)).first()

    # 如果两个表都有数据，则完全跳过
    if has_heat_data and has_pitfall_data:
        return
        
    print("正在初始化/补充模拟数据...")
    
    categories = ["玄幻", "都市", "仙侠", "科幻", "历史", "奇闻异事"]
    statuses = ["连载", "完结"]
    
    # 如果没有基础数据，生成基础数据
    if not has_heat_data:
        for i in range(50):
            book_id = str(i + 1000)
            title = f"测试小说_{i+1}"
            cat = random.choice(categories)
            status = random.choice(statuses)
            heat = random.uniform(1000, 100000)
            
            # 1. Platform Heat
            p_heat = AdsPlatformHeat(
                book_id=book_id,
                title=title,
                category1_name=cat,
                rank_date=datetime.now().date(),
                numeric_popularity=heat,
                prev_day_popularity=heat * 0.9,
                popularity_growth_rate=0.1,
                is_new_book=1 if i < 10 else 0
            )
            session.add(p_heat)
            
            # 2. Capital LTV
            ltv = AdsCapitalLtv(
                book_id=book_id,
                title=title,
                total_words=random.randint(100000, 3000000),
                avg_popularity=heat,
                status=status,
                ltv_score=random.uniform(60, 99),
                ip_value_level="S" if heat > 80000 else "A"
            )
            session.add(ltv)
            
            # 3. Purchasing Power
            power = AdsCapitalFuturePurchasingPower(
                book_id=book_id,
                title=title,
                avg_arpu=random.uniform(10, 200),
                avg_fan_quality=random.uniform(0, 1),
                investment_value_level="High"
            )
            session.add(power)
            
            # 5. Recommendation
            rec = AdsUserLayeredRecommendation(
                book_id=book_id,
                title=title,
                category1_name=cat,
                numeric_popularity=heat,
                numeric_score=random.uniform(7.0, 9.8)
            )
            session.add(rec)
            
        # 6. Author Reason (聚合)
        for cat in categories:
            reason = AdsAuthorReason(
                category1_name=cat,
                avg_popularity=random.uniform(5000, 20000),
                avg_score=random.uniform(7.5, 8.5),
                words_range="100w-200w"
            )
            session.add(reason)

    # 如果没有避坑数据，专门补充避坑数据
    if not has_pitfall_data:
        print("补充高热低分避坑数据...")
        for i in range(5):
            book_id = str(2000 + i)
            title = f"避坑指南_{i+1}"
            pit = AdsUserAvoidPitfalls(
                book_id=book_id,
                title=title,
                is_high_heat_low_score=1,
                numeric_popularity=random.uniform(50000, 90000),
                numeric_score=random.uniform(2.0, 4.5),
                avoidance_advice="营销过猛，内容空洞，建议避雷",
                risk_level="High",
                recommendation_weight=0.1
            )
            session.add(pit)

    session.commit()
    print("模拟数据初始化/更新完成")
