from fastapi import APIRouter, Depends
from sqlmodel import Session
from backend.core.database import get_session
from backend.services.platform import PlatformService
from backend.schemas.response import ResponseBase
from typing import List, Any, Optional

router = APIRouter()

@router.get("/heat-growth", response_model=ResponseBase[List[Any]])
def get_heat_growth(rank_name: str = None, session: Session = Depends(get_session)):
    """
    获取每部作品的热度增长率 Top N
    
    Args:
        rank_name: 可选，榜单名称（如：人气榜、推荐榜、新书）
    """
    service = PlatformService(session)
    data = service.get_heat_growth_ranking(rank_name=rank_name)
    return ResponseBase(data=data)

@router.get("/new-book-trend", response_model=ResponseBase[List[Any]])
def get_new_book_trend(session: Session = Depends(get_session)):
    """
    获取新作品热度变化趋势 (上线 <= 30 天)
    """
    service = PlatformService(session)
    data = service.get_new_book_trend()
    return ResponseBase(data=data)

@router.get("/all-book-trend", response_model=ResponseBase[List[Any]])
def get_all_book_trend(session: Session = Depends(get_session)):
    """
    获取所有作品热度变化趋势
    """
    service = PlatformService(session)
    data = service.get_all_book_trend()
    return ResponseBase(data=data)

@router.get("/ranking-trend", response_model=ResponseBase[List[Any]])
def get_ranking_trend(session: Session = Depends(get_session)):
    """
    获取榜单趋势分析（德不配位检测）
    """
    service = PlatformService(session)
    data = service.get_ranking_trend_analysis()
    return ResponseBase(data=data)

@router.get("/new-book-monthly-growth", response_model=ResponseBase[List[Any]])
def get_new_book_monthly_growth(session: Session = Depends(get_session)):
    """
    获取新书月度人气增长分析
    统计每个月新书的平均人气值
    """
    service = PlatformService(session)
    data = service.get_new_book_monthly_growth()
    return ResponseBase(data=data)

@router.get("/category-counts", response_model=ResponseBase[List[Any]])
def get_category_counts(session: Session = Depends(get_session)):
    """
    获取所有一级分类及其数量
    """
    from backend.services.category import CategoryService
    service = CategoryService(session)
    data = service.get_category_counts()
    return ResponseBase(data=data)

@router.get("/ranking-comparison", response_model=ResponseBase[List[Any]])
def get_ranking_comparison(rank_name: str = '大热', limit: int = 50, session: Session = Depends(get_session)):
    """
    获取排行榜对比数据
    
    Args:
        rank_name: 榜单名称，默认为'大热'
        limit: 返回的记录数量，默认50
    """
    service = PlatformService(session)
    data = service.get_ranking_comparison(rank_name=rank_name, limit=limit)
    return ResponseBase(data=data)


@router.get("/heat-score-scatter", response_model=ResponseBase[List[Any]])
def get_heat_score_scatter(limit: int = 1000, session: Session = Depends(get_session)):
    service = PlatformService(session)
    data = service.get_heat_score_scatter(limit=limit)
    return ResponseBase(data=data)
