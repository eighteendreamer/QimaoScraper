from sqlmodel import Session
from backend.models.models import AdsPlatformHeat
from typing import List, Dict

class CategoryService:
    def __init__(self, session: Session):
        self.session = session
    
    def get_category_counts(self) -> List[Dict]:
        """
        获取所有一级分类及其数量
        """
        # 查询所有不同的 category1_name 及其数量
        from sqlalchemy import text
        statement = text("""
        SELECT category1_name, COUNT(*) as count
        FROM ads_platform_heat
        WHERE category1_name IS NOT NULL AND category1_name != ''
        GROUP BY category1_name
        ORDER BY count DESC
        """)
        
        result = self.session.execute(statement)
        rows = result.fetchall()
        
        categories = []
        for row in rows:
            categories.append({
                "category": row[0],
                "count": row[1]
            })
        
        return categories