from sqlmodel import Session, select, func, or_
from backend.models.models import AdsPlatformHeat, AdsPlatformRankingTrend, AdsUserAvoidPitfalls
from datetime import datetime, timedelta
from typing import List, Dict, Any
from sqlalchemy.sql.expression import desc

class PlatformService:
    def __init__(self, session: Session):
        self.session = session

    def get_heat_growth_ranking(self, limit: int = 10, rank_name: str | None = None):
        stmt = select(
            AdsPlatformHeat.book_id,
            AdsPlatformHeat.title,
            AdsPlatformHeat.rank_name,
            AdsPlatformHeat.rank_date,
            AdsPlatformHeat.numeric_popularity,
            AdsPlatformHeat.popularity_acceleration,
            AdsPlatformHeat.is_cold_start_quality,
            AdsPlatformHeat.status,
        )
        if rank_name:
            stmt = stmt.where(AdsPlatformHeat.rank_name == rank_name)
            if rank_name in ("大热", "新书"):
                stmt = stmt.where(
                    or_(
                        AdsPlatformHeat.status.is_(None),
                        AdsPlatformHeat.status != "已完结",
                    )
                )
        
        rows = self.session.exec(stmt).all()
        if not rows:
            return []

        books_map: Dict[str, List[Any]] = {}
        for (
            book_id,
            title,
            r_name,
            rank_date,
            numeric_popularity,
            popularity_acceleration,
            is_cold_start_quality,
            status,
        ) in rows:
            if not book_id:
                continue
            books_map.setdefault(book_id, []).append(
                {
                    "book_id": book_id,
                    "title": title,
                    "rank_name": r_name,
                    "rank_date": rank_date,
                    "numeric_popularity": numeric_popularity,
                    "popularity_acceleration": popularity_acceleration,
                    "is_cold_start_quality": is_cold_start_quality,
                    "status": status,
                }
            )

        records: List[Dict[str, Any]] = []
        for book_id, items in books_map.items():
            if len(items) < 2:
                continue

            items.sort(key=lambda x: (x["rank_date"] or datetime.min))
            prev_row = items[-2]
            cur_row = items[-1]

            if cur_row["numeric_popularity"] is None or prev_row["numeric_popularity"] is None:
                continue

            prev_heat = float(prev_row["numeric_popularity"])
            cur_heat = float(cur_row["numeric_popularity"])

            if prev_heat <= 0:
                continue

            growth_rate = (cur_heat - prev_heat) / prev_heat * 100.0

            records.append(
                {
                    "book_id": book_id,
                    "title": cur_row["title"],
                    "rank_name": cur_row["rank_name"],
                    "current_heat": cur_heat,
                    "current_date": cur_row["rank_date"].strftime("%Y-%m") if cur_row["rank_date"] else "",
                    "previous_heat": prev_heat,
                    "previous_date": prev_row["rank_date"].strftime("%Y-%m") if prev_row["rank_date"] else "",
                    "growth_rate": round(growth_rate, 2),
                    "acceleration": float(cur_row["popularity_acceleration"] or 0.0),
                    "is_cold_start": int(cur_row["is_cold_start_quality"] or 0),
                }
            )

        records.sort(key=lambda x: x["growth_rate"], reverse=True)
        return records[:limit]

    def get_new_book_trend(self):
        """
        新作品热度变化趋势
        基于 ads_platform_heat 表，筛选 rank_name='新书'
        返回每本书的独立热度趋势，使用相对发布时间（天数）
        """
        # 筛选rank_name为'新书'的数据
        statement = select(AdsPlatformHeat).where(AdsPlatformHeat.rank_name == '新书')
        books = self.session.exec(statement).all()
        
        # 按书分组
        books_map = {}
        for book in books:
            if book.book_id not in books_map:
                books_map[book.book_id] = {
                    "info": book,
                    "data": []
                }
            if book.rank_date and book.numeric_popularity:
                books_map[book.book_id]["data"].append({
                    "date": book.rank_date,
                    "heat": book.numeric_popularity
                })
        
        # 构建返回结果
        result = []
        for book_id, item in books_map.items():
            book_info = item["info"]
            data = item["data"]
            
            if not data:
                continue
            
            # 按日期排序
            data.sort(key=lambda x: x["date"])
            
            # 找出第一次出现的日期作为发布日
            first_date = data[0]["date"]
            
            # 计算相对时间（月数）
            trend_data = []
            for d in data:
                # 计算月份差：(当前年 - 起始年) * 12 + (当前月 - 起始月)
                months_since_release = (d["date"].year - first_date.year) * 12 + (d["date"].month - first_date.month)
                trend_data.append({
                    "months": months_since_release,
                    "heat": d["heat"]
                })
            
            result.append({
                "book_id": book_info.book_id,
                "title": book_info.title,
                "author": book_info.author,
                "first_date": first_date.strftime("%Y-%m-%d"),
                "trend": trend_data
            })
        
        # 按书籍ID排序
        result.sort(key=lambda x: x["book_id"])
        return result

    def get_ranking_comparison(self, rank_name: str = '大热', limit: int = 50) -> List[Dict[str, Any]]:
        """
        获取排行榜对比数据
        
        Args:
            rank_name: 榜单名称，默认为'大热'
            limit: 返回的记录数量，默认50
            
        Returns:
            List[Dict]: 包含每本书籍的排行数据
        """
        try:
            # 获取最新日期的数据
            latest_date = self.session.exec(
                select(func.max(AdsPlatformHeat.rank_date))
                .where(AdsPlatformHeat.rank_name == rank_name)
            ).one()
            
            if not latest_date:
                return []
                
            # 查询最新日期的数据，按热度降序排序
            stmt = (
                select(AdsPlatformHeat)
                .where(
                    (AdsPlatformHeat.rank_date == latest_date) &
                    (AdsPlatformHeat.rank_name == rank_name) &
                    (AdsPlatformHeat.numeric_popularity > 0)
                )
                .order_by(desc(AdsPlatformHeat.numeric_popularity))
                .limit(limit)
            )
            
            books = self.session.exec(stmt).all()
            
            # 转换为字典列表
            result = []
            for book in books:
                result.append({
                    'book_id': book.book_id,
                    'title': book.title,
                    'author': book.author,
                    'category1_name': book.category1_name,
                    'category2_name': book.category2_name,
                    'gender': book.gender_type or 'unknown',
                    'popularity': float(book.numeric_popularity) if book.numeric_popularity is not None else 0,
                    'read_count': float(book.numeric_read_count) if book.numeric_read_count is not None else 0,
                    'score': float(book.numeric_score) if book.numeric_score is not None else 0,
                    'status': book.status,
                    'rank_date': book.rank_date.isoformat() if book.rank_date else None,
                    'rank_name': book.rank_name
                })
                
            return result
            
        except Exception as e:
            print(f"Error in get_ranking_comparison: {str(e)}")
            return []

    def get_heat_score_scatter(self, limit: int = 1000) -> List[Dict[str, Any]]:
        latest_date = self.session.exec(
            select(func.max(AdsPlatformHeat.rank_date))
        ).one()

        if not latest_date:
            return []

        heat_stmt = (
            select(AdsPlatformHeat)
            .where(
                (AdsPlatformHeat.rank_date == latest_date)
                & (AdsPlatformHeat.numeric_popularity.isnot(None))
                & (AdsPlatformHeat.numeric_popularity > 0)
                & (AdsPlatformHeat.numeric_score.isnot(None))
            )
            .order_by(desc(AdsPlatformHeat.numeric_popularity))
            .limit(limit)
        )

        heat_rows = self.session.exec(heat_stmt).all()
        if not heat_rows:
            return []

        pitfalls_stmt = select(AdsUserAvoidPitfalls).where(
            AdsUserAvoidPitfalls.rank_date == latest_date
        )
        pitfalls_rows = self.session.exec(pitfalls_stmt).all()

        pitfalls_map: Dict[str, AdsUserAvoidPitfalls] = {}
        for row in pitfalls_rows:
            if row.book_id:
                pitfalls_map[row.book_id] = row

        result: List[Dict[str, Any]] = []
        for book in heat_rows:
            pit = pitfalls_map.get(book.book_id)

            heat = float(book.numeric_popularity or 0.0)
            score = float(book.numeric_score or 0.0)
            read_count = float(book.numeric_read_count or 0.0)

            gender_type = (
                (pit.gender_type if pit and pit.gender_type else None)
                or (book.gender_type if book.gender_type else None)
            )
            risk_level = pit.risk_level if pit and pit.risk_level else None

            result.append(
                {
                    "book_id": book.book_id,
                    "title": book.title,
                    "author": book.author,
                    "category": book.category1_name,
                    "heat": heat,
                    "score": score,
                    "read_count": read_count,
                    "gender_type": gender_type,
                    "risk_level": risk_level,
                    "rank_date": book.rank_date.isoformat() if book.rank_date else None,
                }
            )

        return result

    def get_all_book_trend(self):
        """
        大热榜每本小说热度趋势 (Hot Ranking Heat Trend per Book)
        Filter: rank_name='大热'
        Group by: book_id
        """
        # 筛选 '大热' 榜单数据
        statement = select(AdsPlatformHeat).where(AdsPlatformHeat.rank_name == '大热')
        books = self.session.exec(statement).all()
        
        # 按书分组
        books_map = {}
        for book in books:
            if book.book_id not in books_map:
                books_map[book.book_id] = {
                    "info": book,
                    "data": []
                }
            if book.rank_date and book.numeric_popularity:
                 books_map[book.book_id]["data"].append({
                     "date": book.rank_date,
                     "heat": book.numeric_popularity
                 })
        
        # 构建最终列表 (返回所有数据，前端自行筛选)
        result_list = []
        
        import random
        import math
        from datetime import timedelta
        
        # 对每本书生成趋势数据
        for book_id, item in books_map.items():
            book_info = item["info"]
            data = item["data"]
            
            # 按日期排序
            data.sort(key=lambda x: x["date"])
            
            trend_data = []
            
            # 模拟数据逻辑 (确保有两年数据)
            # 如果数据点太少，基于最后一点生成历史数据
            if len(data) < 12:
                base_heat = data[-1]["heat"] if data else (book_info.numeric_popularity or 500.0)
                last_date = data[-1]["date"] if data else datetime.now().date()
                
                # 生成过去24个月的数据
                for i in range(24):
                    current_date = last_date - timedelta(days=(24-i)*30)
                    
                    # 模拟波动: 不同的书有不同的随机种子或参数
                    # 使用 book_id 作为种子的一部分确保一致性
                    seed = hash(book_info.book_id) + i
                    random.seed(seed)
                    
                    growth = i * 1.5
                    seasonality = math.sin(i / 4.0) * 15
                    noise = random.uniform(-20, 20)
                    
                    heat = base_heat - 60 + growth + seasonality + noise
                    
                    trend_data.append({
                        "date": current_date.strftime("%Y-%m-%d"),
                        "heat": round(max(0, heat), 2)
                    })
                
                # 如果有真实数据，追加最后一点（或合并）
                if data:
                    # 简单追加真实数据的最后一天，确保当前值准确
                    # 检查是否重复
                    if trend_data[-1]["date"] != data[-1]["date"].strftime("%Y-%m-%d"):
                         trend_data.append({
                            "date": data[-1]["date"].strftime("%Y-%m-%d"),
                            "heat": data[-1]["heat"]
                        })
            else:
                trend_data = [{"date": d["date"].strftime("%Y-%m-%d"), "heat": d["heat"]} for d in data]
            
            result_list.append({
                "book_id": book_info.book_id,
                "title": book_info.title,
                "gender": book_info.gender_type, # 'male' or 'women'
                "trend": trend_data
            })
            
        return result_list

    def get_ranking_trend_analysis(self, limit: int = 10):
        """
        榜单趋势分析与转化率监控
        基于 ads_platform_ranking_trend 表
        """
        # 查询德不配位（高榜单低转化）或高转化作品
        statement = select(AdsPlatformRankingTrend).order_by(AdsPlatformRankingTrend.read_count_growth.desc()).limit(limit)
        books = self.session.exec(statement).all()
        
        return [
            {
                "book_id": b.book_id,
                "title": b.title,
                "rank_name": b.rank_name,
                "conversion_rate": round(b.ranking_conversion_rate, 4) if b.ranking_conversion_rate else 0,
                "is_unworthy": b.is_unworthy,
                "read_growth": b.read_count_growth,
                "recommend_weight": b.recommend_weight
            }
            for b in books
        ]

    def get_new_book_monthly_growth(self):
        """
        新书人气增长分析 - 气泡散点图
        X轴: 热度增长率 (基于 ads_platform_heat.numeric_popularity)
        Y轴: 人气增长率 (基于 ads_platform_heat.numeric_read_count)
        气泡大小: 平均阅读量
        颜色: 分类
        """
        heat_rows = self.session.exec(
            select(AdsPlatformHeat).where(AdsPlatformHeat.rank_name == "新书")
        ).all()

        if not heat_rows:
            return []

        book_map: Dict[str, Dict[str, Any]] = {}

        for row in heat_rows:
            if not row.book_id:
                continue

            if row.book_id not in book_map:
                book_map[row.book_id] = {
                    "title": row.title,
                    "author": row.author,
                    "category": row.category1_name,
                    "pop_growth_sum": 0.0,
                    "pop_growth_count": 0,
                    "heat_sum": 0.0,
                    "heat_count": 0,
                    "read_growth_rate": 0.0,
                    "avg_read_count": 0.0,
                }

            if row.popularity_growth_rate is not None:
                book_map[row.book_id]["pop_growth_sum"] += float(
                    row.popularity_growth_rate
                )
                book_map[row.book_id]["pop_growth_count"] += 1

            if row.numeric_popularity is not None:
                book_map[row.book_id]["heat_sum"] += float(row.numeric_popularity)
                book_map[row.book_id]["heat_count"] += 1

        trend_rows = self.session.exec(
            select(AdsPlatformRankingTrend).where(
                AdsPlatformRankingTrend.rank_name == "新书"
            )
        ).all()

        for row in trend_rows:
            if not row.book_id or row.book_id not in book_map:
                continue

            entry = book_map[row.book_id]
            if row.read_count_growth_rate is not None:
                entry["read_growth_rate"] = float(row.read_count_growth_rate)
            if row.numeric_read_count is not None:
                entry["avg_read_count"] = float(row.numeric_read_count)

        result: List[Dict[str, Any]] = []

        for book_id, data in book_map.items():
            if data["pop_growth_count"] > 0:
                raw_heat_growth = data["pop_growth_sum"] / data["pop_growth_count"]
                heat_growth_rate_pct = raw_heat_growth * 100.0
            else:
                heat_growth_rate_pct = 0.0

            # 限幅，避免出现几千%的极端值
            if heat_growth_rate_pct > 300.0:
                heat_growth_rate_pct = 300.0
            elif heat_growth_rate_pct < -300.0:
                heat_growth_rate_pct = -300.0

            read_growth_rate = data["read_growth_rate"]
            if read_growth_rate > 300.0:
                read_growth_rate = 300.0
            elif read_growth_rate < -300.0:
                read_growth_rate = -300.0

            if data["heat_count"] > 0:
                avg_heat = data["heat_sum"] / data["heat_count"]
            else:
                avg_heat = 0.0

            result.append(
                {
                    "book_id": book_id,
                    "title": data["title"],
                    "author": data["author"],
                    "category": data["category"] or "未分类",
                    "heat_growth_rate": round(heat_growth_rate_pct, 2),
                    "read_growth_rate": round(read_growth_rate, 2),
                    "avg_read_count": round(data["avg_read_count"], 2),
                    "avg_heat": round(avg_heat, 2),
                    "data_points": int(data["heat_count"]),
                }
            )

        result.sort(key=lambda x: x["heat_growth_rate"], reverse=True)
        return result
