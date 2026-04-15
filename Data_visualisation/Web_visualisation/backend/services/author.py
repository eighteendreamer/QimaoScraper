from sqlmodel import Session, select, func
from backend.models.models import (
    AdsAuthorReason,
    AdsCapitalLtv,
    AdsAuthorAttenuationEffect,
    AdsPlatformHeat,
)

class AuthorService:
    def __init__(self, session: Session):
        self.session = session

    def get_category_avg_heat(self):
        """
        各类别平均热度
        基于 ads_platform_heat 表，按小说去重后计算分类平均热度
        """
        # 1) 先按 (category1_name, book_id) 聚合，得到每本书在该分类下的平均热度
        stmt = (
            select(
                AdsPlatformHeat.category1_name,
                AdsPlatformHeat.book_id,
                func.avg(AdsPlatformHeat.numeric_popularity),
            )
            .where(
                AdsPlatformHeat.category1_name.is_not(None),
                AdsPlatformHeat.book_id.is_not(None),
                AdsPlatformHeat.numeric_popularity.is_not(None),
            )
            .group_by(AdsPlatformHeat.category1_name, AdsPlatformHeat.book_id)
        )

        rows = self.session.exec(stmt).all()

        # 2) 再在 Python 侧按分类聚合，计算“每类题材平均热度”
        category_stats: dict[str, dict[str, float]] = {}
        for category, _book_id, book_avg_heat in rows:
            if category is None or book_avg_heat is None:
                continue
            if category not in category_stats:
                category_stats[category] = {"sum_heat": 0.0, "count": 0}
            category_stats[category]["sum_heat"] += float(book_avg_heat)
            category_stats[category]["count"] += 1

        result = []
        for category, agg in category_stats.items():
            if agg["count"] == 0:
                avg_heat = 0.0
            else:
                avg_heat = agg["sum_heat"] / agg["count"]
            result.append({"category": category, "avg_heat": round(avg_heat, 2)})

        # 按平均热度从高到低排序，便于前端展示
        result.sort(key=lambda x: x["avg_heat"], reverse=True)
        return result

    def get_wordcount_vs_heat(self):
        """
        字数与热度关系
        基于 ads_capital_ltv 表 (含有 total_words 和 avg_popularity)
        """
        statement = select(AdsCapitalLtv.total_words, AdsCapitalLtv.avg_popularity).where(AdsCapitalLtv.total_words != None).limit(500) # 限制点数防止前端卡顿
        results = self.session.exec(statement).all()
        
        return [{"word_count": r[0], "heat": r[1]} for r in results if r[0] and r[1]]

    def get_status_heat_compare(self):
        """
        完结 vs 连载热度对比
        基于 ads_capital_ltv 表
        """
        statement = select(AdsCapitalLtv.status, func.avg(AdsCapitalLtv.avg_popularity)).group_by(AdsCapitalLtv.status)
        results = self.session.exec(statement).all()
        return [{"status": r[0], "avg_heat": round(r[1], 2) if r[1] else 0} for r in results if r[0]]

    def get_attenuation_analysis(self, limit: int = 10):
        """
        获取热度衰减分析数据
        基于 ads_author_attenuation_effect
        """
        statement = select(AdsAuthorAttenuationEffect).where(AdsAuthorAttenuationEffect.status == "已完结").order_by(AdsAuthorAttenuationEffect.avg_attenuation_rate.desc()).limit(limit)
        results = self.session.exec(statement).all()
        
        return [
            {
                "book_id": r.book_id,
                "title": r.title,
                "attenuation_rate": round(r.avg_attenuation_rate, 4) if r.avg_attenuation_rate else 0,
                "lifecycle_days": r.lifecycle_days,
                "recommended_new_book_days": r.recommended_new_book_days,
                "has_severe_attenuation": r.has_severe_attenuation
            }
            for r in results
        ]
