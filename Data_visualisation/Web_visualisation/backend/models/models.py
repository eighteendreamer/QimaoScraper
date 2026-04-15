from typing import Optional
from sqlmodel import Field, SQLModel
from datetime import date, datetime


class AdsPlatformHeat(SQLModel, table=True):
    __tablename__ = "ads_platform_heat"
    book_id: Optional[str] = Field(default=None, primary_key=True)
    title: Optional[str] = None
    author: Optional[str] = None
    category1_name: Optional[str] = None
    category2_name: Optional[str] = None
    rank_name: Optional[str] = None
    rank_date: Optional[date] = None
    created_at: Optional[datetime] = None
    numeric_popularity: Optional[float] = None
    numeric_read_count: Optional[float] = None
    numeric_score: Optional[float] = None
    status: Optional[str] = None
    gender_type: Optional[str] = None
    prev_day_popularity: Optional[float] = None
    popularity_diff: Optional[float] = None
    popularity_growth_rate: Optional[float] = None
    prev_popularity_diff: Optional[float] = None
    popularity_acceleration: Optional[float] = None
    category_avg_growth_rate: Optional[float] = None
    is_new_book: Optional[int] = None
    is_high_growth: Optional[int] = None
    is_cold_start_quality: Optional[int] = None
    heat_level: Optional[str] = None


class AdsPlatformRankingTrend(SQLModel, table=True):
    __tablename__ = "ads_platform_ranking_trend"
    book_id: Optional[str] = Field(default=None, primary_key=True)
    title: Optional[str] = None
    author: Optional[str] = None
    rank_name: Optional[str] = None
    category1_name: Optional[str] = None
    rank_date: Optional[date] = None
    numeric_popularity: Optional[float] = None
    numeric_read_count: Optional[float] = None
    numeric_score: Optional[float] = None
    status: Optional[str] = None
    gender_type: Optional[str] = None
    prev_read_count: Optional[float] = None
    read_count_growth: Optional[float] = None
    read_count_growth_rate: Optional[float] = None
    ranking_conversion_rate: Optional[float] = None
    is_unworthy: Optional[int] = None
    is_high_conversion: Optional[int] = None
    recommend_weight: Optional[float] = None


class AdsAuthorReason(SQLModel, table=True):
    __tablename__ = "ads_author_reason"
    category1_name: Optional[str] = Field(default=None, primary_key=True)
    category2_name: Optional[str] = None
    words_range: Optional[str] = None
    status: Optional[str] = None
    has_hot_keywords: Optional[int] = None
    is_golden_range: Optional[int] = None
    book_count: Optional[int] = None
    avg_popularity: Optional[float] = None
    avg_score: Optional[float] = None
    avg_words: Optional[float] = None
    avg_title_length: Optional[float] = None
    heat_index: Optional[float] = None


class AdsAuthorAttenuationEffect(SQLModel, table=True):
    __tablename__ = "ads_author_attenuation_effect"
    book_id: Optional[str] = Field(default=None, primary_key=True)
    title: Optional[str] = None
    author: Optional[str] = None
    category1_name: Optional[str] = None
    status: Optional[str] = None
    gender_type: Optional[str] = None
    peak_popularity: Optional[float] = None
    lowest_popularity: Optional[float] = None
    avg_attenuation_rate: Optional[float] = None
    avg_attenuation_speed: Optional[float] = None
    lifecycle_days: Optional[int] = None
    avg_score: Optional[float] = None
    has_severe_attenuation: Optional[int] = None
    total_attenuation: Optional[float] = None
    attenuation_type: Optional[str] = None
    recommended_new_book_days: Optional[float] = None


class AdsCapitalAdaptationPotential(SQLModel, table=True):
    __tablename__ = "ads_capital_adaptation_potential"
    book_id: Optional[str] = Field(default=None, primary_key=True)
    title: Optional[str] = None
    author: Optional[str] = None
    gender_type: Optional[str] = None
    category1_name: Optional[str] = None
    category2_name: Optional[str] = None
    stability_score: Optional[float] = None
    category_score: Optional[float] = None
    retention_score: Optional[float] = None
    author_score: Optional[float] = None
    topic_score: Optional[float] = None
    adaptation_score: Optional[float] = None
    adaptation_rank: Optional[int] = None


class AdsCapitalFuturePurchasingPower(SQLModel, table=True):
    __tablename__ = "ads_capital_future_purchasing_power"
    book_id: Optional[str] = Field(default=None, primary_key=True)
    title: Optional[str] = None
    author: Optional[str] = None
    category1_name: Optional[str] = None
    gender_type: Optional[str] = None
    avg_arpu: Optional[float] = None
    max_arpu: Optional[float] = None
    avg_fan_quality: Optional[float] = None
    has_payment_rank: Optional[int] = None
    is_high_arpu_book: Optional[int] = None
    avg_score: Optional[float] = None
    avg_read_count: Optional[float] = None
    avg_popularity: Optional[float] = None
    appearance_count: Optional[int] = None
    fan_value_score: Optional[float] = None
    investment_value_level: Optional[str] = None
    investment_recommendation: Optional[str] = None


class AdsCapitalLtv(SQLModel, table=True):
    __tablename__ = "ads_capital_ltv"
    book_id: Optional[str] = Field(default=None, primary_key=True)
    title: Optional[str] = None
    author: Optional[str] = None
    category1_name: Optional[str] = None
    category2_name: Optional[str] = None
    status: Optional[str] = None
    gender_type: Optional[str] = None
    total_heat_integral: Optional[float] = None
    avg_popularity: Optional[float] = None
    peak_popularity: Optional[float] = None
    lowest_popularity: Optional[float] = None
    appearance_count: Optional[int] = None
    first_rank_date: Optional[date] = None
    latest_rank_date: Optional[date] = None
    avg_score: Optional[float] = None
    avg_read_count: Optional[float] = None
    total_words: Optional[float] = None
    lifecycle_days: Optional[int] = None
    daily_avg_heat: Optional[float] = None
    heat_volatility: Optional[float] = None
    heat_stability: Optional[float] = None
    ip_type: Optional[str] = None
    ltv_score: Optional[float] = None
    ip_value_level: Optional[str] = None
    adaptation_suggestion: Optional[str] = None


class AdsUserAvoidPitfalls(SQLModel, table=True):
    __tablename__ = "ads_user_avoid_pitfalls"
    book_id: Optional[str] = Field(default=None, primary_key=True)
    title: Optional[str] = None
    author: Optional[str] = None
    category1_name: Optional[str] = None
    category2_name: Optional[str] = None
    rank_name: Optional[str] = None
    gender_type: Optional[str] = None
    numeric_popularity: Optional[float] = None
    numeric_score: Optional[float] = None
    numeric_read_count: Optional[float] = None
    rank_date: Optional[date] = None
    heat_score_ratio: Optional[float] = None
    is_high_heat_low_score: Optional[int] = None
    is_suspicious_boost: Optional[int] = None
    read_conversion: Optional[float] = None
    is_low_conversion: Optional[int] = None
    risk_level: Optional[str] = None
    recommendation_weight: Optional[float] = None
    avoidance_advice: Optional[str] = None


class AdsUserLayeredRecommendation(SQLModel, table=True):
    __tablename__ = "ads_user_layered_recommendation"
    book_id: Optional[str] = Field(default=None, primary_key=True)
    title: Optional[str] = None
    author: Optional[str] = None
    category1_name: Optional[str] = None
    category2_name: Optional[str] = None
    gender_type: Optional[str] = None
    numeric_popularity: Optional[float] = None
    numeric_score: Optional[float] = None
    numeric_read_count: Optional[float] = None
    status: Optional[str] = None
    category_heat_rank: Optional[int] = None
    subcategory_heat_rank: Optional[int] = None
    category_avg_popularity: Optional[float] = None
    relative_heat: Optional[float] = None
    is_niche_hit: Optional[int] = None
    is_high_score_niche: Optional[int] = None
    niche_recommendation_score: Optional[float] = None
    recommendation_level: Optional[str] = None
