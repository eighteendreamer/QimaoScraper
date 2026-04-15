from sqlmodel import Session, select
from backend.models.models import AdsCapitalLtv, AdsCapitalFuturePurchasingPower, AdsPlatformHeat, AdsCapitalAdaptationPotential

class CapitalService:
    def __init__(self, session: Session):
        self.session = session

    def get_ip_value_ranking(self, limit: int = 10):
        """
        作品热度积分（IP 价值）
        基于 ads_capital_ltv 表
        """
        statement = select(AdsCapitalLtv).order_by(AdsCapitalLtv.ltv_score.desc()).limit(limit)
        books = self.session.exec(statement).all()
        
        result = []
        for book in books:
            result.append({
                "book_id": book.book_id,
                "title": book.title,
                "ip_value": round(book.ltv_score, 2) if book.ltv_score else 0,
                "ip_value_level": book.ip_value_level,
                "total_heat_integral": book.total_heat_integral,
                "ip_type": book.ip_type,
                "adaptation_suggestion": book.adaptation_suggestion,
                "heat_volatility": book.heat_volatility
            })
            
        return result

    def get_payment_power(self):
        """
        粉丝付费能力分析
        基于 ads_capital_future_purchasing_power 表
        关联 ads_platform_heat 获取热度作为粉丝数参考
        """
        statement = select(AdsCapitalFuturePurchasingPower, AdsPlatformHeat).join(
            AdsPlatformHeat, AdsCapitalFuturePurchasingPower.book_id == AdsPlatformHeat.book_id
        ).limit(200)
        
        results = self.session.exec(statement).all()
        
        data = []
        for power, heat in results:
            fans_count = heat.numeric_popularity if heat.numeric_popularity is not None else 0

            # avg_fan_quality 是一个评分指标，不是百分比
            # 这里将其压缩到 0~1 之间，避免出现几千上万的“付费率”
            raw_quality = power.avg_fan_quality if power.avg_fan_quality is not None else 0.0
            # 先截断到 [0, 100]
            if raw_quality < 0:
                raw_quality = 0.0
            elif raw_quality > 100:
                raw_quality = 100.0
            payment_rate = raw_quality / 100.0
            
            data.append({
                "book_id": power.book_id,
                "title": power.title,
                "arpu": power.avg_arpu if power.avg_arpu is not None else 0,
                "payment_rate": payment_rate,
                "fans_count": fans_count,
                "fan_quality": power.avg_fan_quality,
                "level": power.investment_value_level,
                "recommendation": power.investment_recommendation
            })

        return data

    def get_adaptation_potential(self, limit: int = 100):
        """
        翻拍潜力分析
        基于 ads_capital_adaptation_potential 表
        返回翻拍潜力排行榜
        """
        statement = select(AdsCapitalAdaptationPotential).order_by(
            AdsCapitalAdaptationPotential.adaptation_rank
        ).limit(limit)

        books = self.session.exec(statement).all()

        result = []
        for book in books:
            result.append({
                "book_id": book.book_id,
                "title": book.title,
                "author": book.author,
                "gender_type": book.gender_type,
                "category1_name": book.category1_name,
                "category2_name": book.category2_name,
                "stability_score": round(book.stability_score, 4) if book.stability_score else 0,
                "category_score": round(book.category_score, 4) if book.category_score else 0,
                "retention_score": round(book.retention_score, 4) if book.retention_score else 0,
                "author_score": round(book.author_score, 4) if book.author_score else 0,
                "topic_score": round(book.topic_score, 4) if book.topic_score else 0,
                "adaptation_score": round(book.adaptation_score, 4) if book.adaptation_score else 0,
                "adaptation_rank": book.adaptation_rank
            })

        return result
