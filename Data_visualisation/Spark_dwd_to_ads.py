from pyspark.sql import SparkSession, Window
from pyspark.sql.functions import (
    col, lit, when, lag, avg, max, min, sum as spark_sum, count, dense_rank, first,
    desc, least, row_number, length, datediff, stddev, countDistinct, concat_ws, log10
)
from pyspark.sql.types import *
import logging
from sqlalchemy import create_engine

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class DWDToADSProcessor:
    """DWD层到ADS层的特征工程处理 - 严格按照数仓建模方案创建9个ADS表"""
    
    def __init__(self, hive_database="hive_QimaoScraper"):
        self.hive_database = hive_database
        self.spark = None
        # 初始化 MySQL 连接引擎
        # Note: 确保运行环境安装了 sqlalchemy 和 pymysql
        self.mysql_engine = create_engine("mysql+pymysql://root:qwer4321@localhost:3306/QimaoScraper_Feature_Data")

    def init_spark(self):
        try:
            self.spark = SparkSession.builder \
                .appName("DWD_to_ADS_Feature_Engineering") \
                .config("spark.sql.warehouse.dir", "/user/hive/warehouse") \
                .config("hive.metastore.uris", "thrift://localhost:9083") \
                .config("spark.sql.shuffle.partitions", "10") \
                .enableHiveSupport() \
                .getOrCreate()
            logger.info("Spark会话初始化成功")
            return self.spark
        except Exception as e:
            logger.error(f"Spark会话初始化失败: {str(e)}")
            raise
 
    def load_dwd_data(self, dwd_table="dwd_novel_data"):
        try:
            df = self.spark.table(f"{self.hive_database}.{dwd_table}")
            logger.info(f"从DWD层加载数据成功，共 {df.count()} 条数据")
            return df
        except Exception as e:
            logger.error(f"加载DWD数据失败: {str(e)}")
            raise

    def create_ads_platform_heat(self, df):
        """平台侧1: ads_platform_heat"""
        try:
            logger.info("开始创建 ads_platform_heat 表...")

            window_by_category = Window.partitionBy("category1_name")

            # 直接使用 DWD 层已计算好的动力学指标
            df_enriched = df.withColumn(
                "category_avg_growth_rate",
                avg("popularity_growth_rate").over(window_by_category)
            ).withColumn(
                "is_high_growth",
                when(col("popularity_growth_rate") > col("category_avg_growth_rate"), lit(1)).otherwise(lit(0))
            ).withColumn(
                "is_cold_start_quality",
                when((col("is_new_book") == 1) & (col("is_high_growth") == 1), lit(1)).otherwise(lit(0))
            ).withColumn(
                "heat_level",
                when(col("numeric_popularity") >= 10000000, lit("爆款"))
                .when(col("numeric_popularity") >= 1000000, lit("热门"))
                .when(col("numeric_popularity") >= 100000, lit("中等"))
                .otherwise(lit("冷门"))
            )
        
            # 优化去重逻辑：保留每个(book_id, rank_name)组合的最新2条记录
            # 用于支持斜率图（上月→本月）的可视化需求
            # 注意：这里的2条记录应该是按rank_date排序的最新两个时间点（可能是不同月份）
            window_dedup = Window.partitionBy("book_id", "rank_name").orderBy(desc("rank_date"), desc("created_at"))
            df_dedup = df_enriched.withColumn("rn_dedup", row_number().over(window_dedup)) \
                                .filter(col("rn_dedup") <= 2) \
                                .drop("rn_dedup")

            logger.info(f"保留最新2条记录后数据量: {df_dedup.count()}")

            # 注释掉旧的"只保留最新快照"逻辑，现在保留最新2条以支持趋势分析
            # 严格按照 MySQL Schema 选取字段
            result = df_dedup.select(
                col("book_id"),
                col("title"),
                col("author"),
                col("category1_name"),
                col("category2_name"),
                col("rank_name"),
                col("rank_date"),
                col("created_at"),
                col("numeric_popularity"),
                col("numeric_read_count"),
                col("numeric_score"),
                col("status"),
                col("gender_type"),
                col("prev_popularity").alias("prev_day_popularity"), # DWD字段重命名
                col("popularity_diff"),
                col("popularity_growth_rate"),
                col("prev_popularity_diff"),
                col("popularity_acceleration"),
                col("category_avg_growth_rate"),
                col("is_new_book"),
                col("is_high_growth"),
                col("is_cold_start_quality"),
                col("heat_level")
            )
            
            logger.info(f"ads_platform_heat 表创建完成，共 {result.count()} 条数据")
            return result
        except Exception as e:
            logger.error(f"创建 ads_platform_heat 失败: {str(e)}")
            raise
    
    def create_ads_platform_ranking_trend(self, df):
        """平台侧2: ads_platform_ranking_trend"""
        try:
            logger.info("开始创建 ads_platform_ranking_trend 表...")
            
            # DWD 已有 prev_read_count，补充增长率计算
            df_enriched = df.withColumn(
                "read_count_growth",
                when(col("prev_read_count").isNotNull(),
                     col("numeric_read_count") - col("prev_read_count"))
                .otherwise(lit(0))
            ).withColumn(
                "read_count_growth_rate",
                when((col("prev_read_count") > 0),
                     ((col("numeric_read_count") - col("prev_read_count")) / col("prev_read_count")) * 100)
                .otherwise(lit(0))
            ).withColumn(
                "ranking_conversion_rate",
                when(col("numeric_popularity") > 0,
                     col("read_count_growth") / col("numeric_popularity") * 100)
                .otherwise(lit(0))
            ).withColumn(
                "is_unworthy",
                when((col("numeric_popularity") > 1000000) & (col("read_count_growth_rate") < 5), lit(1))
                .otherwise(lit(0))
            ).withColumn(
                "is_high_conversion",
                when((col("numeric_score") >= 8.0) & (col("read_count_growth_rate") > 20), lit(1))
                .otherwise(lit(0))
            ).withColumn(
                "recommend_weight",
                (col("numeric_score") / 10) * 0.5 + 
                (when(col("ranking_conversion_rate") > 0, 
                      least(col("ranking_conversion_rate") / 100, lit(1))).otherwise(0)) * 0.5
            )
            
            # 快照
            window_latest = Window.partitionBy("book_id", "rank_name").orderBy(desc("rank_date"))
            df_latest = df_enriched.withColumn("rn", row_number().over(window_latest)).filter(col("rn") == 1).drop("rn")
            
            result = df_latest.select(
                col("book_id"),
                col("title"),
                col("author"),
                col("rank_name"),
                col("category1_name"),
                col("rank_date"),
                col("numeric_popularity"),
                col("numeric_read_count"),
                col("numeric_score"),
                col("status"),
                col("gender_type"),
                col("prev_read_count"),
                col("read_count_growth"),
                col("read_count_growth_rate"),
                col("ranking_conversion_rate"),
                col("is_unworthy"),
                col("is_high_conversion"),
                col("recommend_weight")
            )
            
            return result
        except Exception as e:
            logger.error(f"创建 ads_platform_ranking_trend 失败: {str(e)}")
            raise

    def create_ads_author_reason(self, df):
        """作者侧1: ads_author_reason"""
        try:
            logger.info("开始创建 ads_author_reason 表...")
            
            window_latest = Window.partitionBy("book_id").orderBy(desc("rank_date"))
            df_latest = df.withColumn("rn", row_number().over(window_latest)).filter(col("rn") == 1).drop("rn")
            
            df_enriched = df_latest.withColumn(
                "words_range",
                when(col("numeric_words") < 200000, lit("短篇(<20万)"))
                .when(col("numeric_words") < 500000, lit("中篇(20-50万)"))
                .when(col("numeric_words") < 800000, lit("长篇(50-80万)"))
                .when(col("numeric_words") < 1500000, lit("超长篇(80-150万)"))
                .otherwise(lit("巨著(>150万)"))
            ).withColumn(
                "title_length", when(col("title").isNotNull(), length(col("title"))).otherwise(0)
            ).withColumn(
                "has_hot_keywords",
                when(col("title").rlike("系统|逆袭|重生|穿越|霸总|修仙|玄幻|都市|言情"), lit(1)).otherwise(lit(0))
            ).withColumn(
                "is_golden_range",
                when((col("numeric_words").between(500000, 800000)) & (col("status") == "连载中"), lit(1)).otherwise(lit(0))
            )
            
            result = df_enriched.groupBy(
                "category1_name", "category2_name", "words_range", 
                "status", "has_hot_keywords", "is_golden_range"
            ).agg(
                count("book_id").alias("book_count"),
                avg("numeric_popularity").alias("avg_popularity"),
                avg("numeric_score").alias("avg_score"),
                avg("numeric_words").alias("avg_words"),
                avg("title_length").alias("avg_title_length")
            ).withColumn(
                "heat_index", col("avg_popularity") / 1000000
            )
            
            return result
        except Exception as e:
            logger.error(f"创建 ads_author_reason 失败: {str(e)}")
            raise

    def create_ads_author_attenuation_effect(self, df):
        """作者侧2: ads_author_attenuation_effect"""
        try:
            logger.info("开始创建 ads_author_attenuation_effect 表...")
            
            window_by_book = Window.partitionBy("book_id")
            
            df_enriched = df.withColumn(
                "peak_popularity", max("numeric_popularity").over(window_by_book)
            ).withColumn(
                "attenuation_rate",
                when(col("peak_popularity") > 0,
                     ((col("peak_popularity") - col("numeric_popularity")) / col("peak_popularity")) * 100)
                .otherwise(lit(0))
            ).withColumn(
                "attenuation_speed",
                when((col("prev_popularity") > 0),
                     ((col("prev_popularity") - col("numeric_popularity")) / col("prev_popularity")) * 100)
                .otherwise(lit(0))
            ).withColumn(
                "days_from_peak",
                datediff(col("rank_date"), first("rank_date").over(window_by_book.orderBy(desc("numeric_popularity"))))
            ).withColumn(
                "is_severe_attenuation", when(col("attenuation_rate") >= 80, lit(1)).otherwise(lit(0))
            )
            
            result = df_enriched.groupBy(
                "book_id", "title", "author", "category1_name", "status", "gender_type"
            ).agg(
                max("peak_popularity").alias("peak_popularity"),
                min("numeric_popularity").alias("lowest_popularity"),
                avg("attenuation_rate").alias("avg_attenuation_rate"),
                avg("attenuation_speed").alias("avg_attenuation_speed"),
                max("days_from_peak").alias("lifecycle_days"),
                avg("numeric_score").alias("avg_score"),
                max("is_severe_attenuation").alias("has_severe_attenuation")
            ).withColumn(
                "total_attenuation",
                when(col("peak_popularity") > 0,
                     ((col("peak_popularity") - col("lowest_popularity")) / col("peak_popularity")) * 100)
                .otherwise(lit(0))
            ).withColumn(
                "attenuation_type",
                when(col("total_attenuation") < 20, lit("稳定型"))
                .when(col("total_attenuation") < 50, lit("缓慢衰减"))
                .when(col("total_attenuation") < 80, lit("快速衰减"))
                .otherwise(lit("断崖式衰减"))
            ).withColumn(
                "recommended_new_book_days",
                when(col("avg_attenuation_speed") > 0, (20 / col("avg_attenuation_speed")) * 1).otherwise(lit(90))
            )
            
            return result
        except Exception as e:
            logger.error(f"创建 ads_author_attenuation_effect 失败: {str(e)}")
            raise

    def create_ads_user_layered_recommendation(self, df):
        """用户侧1: ads_user_layered_recommendation"""
        try:
            logger.info("开始创建 ads_user_layered_recommendation 表...")
            
            window_latest = Window.partitionBy("book_id").orderBy(desc("rank_date"))
            df_latest = df.withColumn("rn", row_number().over(window_latest)).filter(col("rn") == 1).drop("rn")
            
            window_by_category = Window.partitionBy("category1_name", "gender_type")
            window_by_subcategory = Window.partitionBy("category1_name", "category2_name", "gender_type")
            
            df_enriched = df_latest.withColumn(
                "category_heat_rank", dense_rank().over(window_by_category.orderBy(desc("numeric_popularity")))
            ).withColumn(
                "subcategory_heat_rank", dense_rank().over(window_by_subcategory.orderBy(desc("numeric_popularity")))
            ).withColumn(
                "category_avg_popularity", avg("numeric_popularity").over(window_by_category)
            ).withColumn(
                "relative_heat",
                when(col("category_avg_popularity") > 0, col("numeric_popularity") / col("category_avg_popularity")).otherwise(lit(0))
            ).withColumn(
                "is_niche_hit",
                when((col("category_heat_rank") <= 10) & (col("numeric_score") >= 8.5), lit(1)).otherwise(lit(0))
            ).withColumn(
                "is_high_score_niche",
                when((col("numeric_score") >= 9.0) & (col("numeric_popularity") < 5000000) & (col("category_heat_rank") <= 5), lit(1)).otherwise(lit(0))
            ).withColumn(
                "niche_recommendation_score",
                (col("numeric_score") / 10) * 0.7 + (col("relative_heat") / 5) * 0.3
            ).withColumn(
                "recommendation_level",
                when(col("niche_recommendation_score") >= 0.9, lit("强烈推荐"))
                .when(col("niche_recommendation_score") >= 0.8, lit("推荐"))
                .when(col("niche_recommendation_score") >= 0.7, lit("可看"))
                .otherwise(lit("一般"))
            )
            
            df_filtered = df_enriched.filter((col("category_heat_rank") <= 20) | (col("numeric_score") >= 8.5))
            
            return df_filtered.select(
                "book_id", "title", "author", "category1_name", "category2_name", "gender_type",
                "numeric_popularity", "numeric_score", "numeric_read_count", "status",
                "category_heat_rank", "subcategory_heat_rank", "category_avg_popularity",
                "relative_heat", "is_niche_hit", "is_high_score_niche",
                "niche_recommendation_score", "recommendation_level"
            )
        except Exception as e:
            logger.error(f"创建 ads_user_layered_recommendation 失败: {str(e)}")
            raise

    def create_ads_user_avoid_pitfalls(self, df):
        """用户侧2: ads_user_avoid_pitfalls"""
        try:
            logger.info("开始创建 ads_user_avoid_pitfalls 表...")
            
            window_latest = Window.partitionBy("book_id").orderBy(desc("rank_date"))
            df_latest = df.withColumn("rn", row_number().over(window_latest)).filter(col("rn") == 1).drop("rn")
            
            df_enriched = df_latest.withColumn(
                "heat_score_ratio",
                when(col("numeric_score") > 0, col("numeric_popularity") / col("numeric_score") / 100000).otherwise(lit(0))
            ).withColumn(
                "is_high_heat_low_score",
                when((col("numeric_popularity") >= 5000000) & (col("numeric_score") < 6.0), lit(1)).otherwise(lit(0))
            ).withColumn(
                "is_suspicious_boost",
                when((col("numeric_popularity") >= 10000000) & (col("numeric_score") < 5.5), lit(1)).otherwise(lit(0))
            ).withColumn(
                "read_conversion",
                when(col("numeric_popularity") > 0, col("numeric_read_count") / col("numeric_popularity") * 100).otherwise(lit(0))
            ).withColumn(
                "is_low_conversion",
                when((col("numeric_popularity") >= 5000000) & (col("read_conversion") < 10), lit(1)).otherwise(lit(0))
            ).withColumn(
                "risk_level",
                when(col("is_suspicious_boost") == 1, lit("高风险"))
                .when(col("is_high_heat_low_score") == 1, lit("中风险"))
                .when(col("is_low_conversion") == 1, lit("低风险"))
                .otherwise(lit("正常"))
            ).withColumn(
                "recommendation_weight",
                when(col("is_suspicious_boost") == 1, lit(0.3))
                .when(col("is_high_heat_low_score") == 1, lit(0.5))
                .when(col("is_low_conversion") == 1, lit(0.7))
                .otherwise(lit(1.0))
            ).withColumn(
                "avoidance_advice",
                when(col("is_suspicious_boost") == 1, lit("强烈建议避开，疑似刷榜"))
                .when(col("is_high_heat_low_score") == 1, lit("谨慎阅读，评分较低"))
                .when(col("is_low_conversion") == 1, lit("注意，热度与实际阅读不符"))
                .otherwise(lit("可正常阅读"))
            )
            
            return df_enriched.select(
                "book_id", "title", "author", "category1_name", "category2_name", "rank_name", "gender_type",
                "numeric_popularity", "numeric_score", "numeric_read_count", "rank_date",
                "heat_score_ratio", "is_high_heat_low_score", "is_suspicious_boost",
                "read_conversion", "is_low_conversion", "risk_level", "recommendation_weight", "avoidance_advice"
            )
        except Exception as e:
            logger.error(f"创建 ads_user_avoid_pitfalls 失败: {str(e)}")
            raise

    def create_ads_capital_ltv(self, df):
        """资本侧1: ads_capital_ltv"""
        try:
            logger.info("开始创建 ads_capital_ltv 表...")
            
            # 使用 DWD 已计算的 total_heat_integral 和 lifecycle_days (Max聚合)
            result = df.groupBy(
                "book_id", "title", "author", "category1_name", "category2_name", 
                "status", "gender_type"
            ).agg(
                max("total_heat_integral").alias("total_heat_integral"), # 积分
                avg("numeric_popularity").alias("avg_popularity"),
                max("numeric_popularity").alias("peak_popularity"),
                min("numeric_popularity").alias("lowest_popularity"),
                count("*").alias("appearance_count"),
                min("rank_date").alias("first_rank_date"),
                max("rank_date").alias("latest_rank_date"),
                avg("numeric_score").alias("avg_score"),
                avg("numeric_read_count").alias("avg_read_count"),
                avg("numeric_words").alias("total_words"),
                max("lifecycle_days").alias("lifecycle_days") # 生命周期
            ).withColumn(
                "daily_avg_heat",
                when(col("lifecycle_days") > 0, col("total_heat_integral") / col("lifecycle_days"))
                .otherwise(col("avg_popularity"))
            ).withColumn(
                "heat_volatility",
                when(col("avg_popularity") > 0, col("peak_popularity") / col("avg_popularity")).otherwise(lit(0))
            ).withColumn(
                "heat_stability",
                when(col("avg_popularity") > 0, col("lowest_popularity") / col("avg_popularity")).otherwise(lit(0))
            ).withColumn(
                "ip_type",
                when((col("heat_volatility") > 3) & (col("lifecycle_days") < 30), lit("短线爆款"))
                .when((col("heat_volatility") <= 2) & (col("lifecycle_days") >= 90), lit("长线稳定"))
                .when(col("heat_volatility") > 2, lit("波动型"))
                .otherwise(lit("成长型"))
            ).withColumn(
                "ltv_score",
                (col("total_heat_integral") / 10000000) * 0.4 + 
                (col("lifecycle_days") / 365) * 0.3 + 
                (col("avg_score") / 10) * 0.2 + 
                (col("heat_stability")) * 0.1
            ).withColumn(
                "ip_value_level",
                when(col("ltv_score") >= 10, lit("SSS级"))
                .when(col("ltv_score") >= 5, lit("SS级"))
                .when(col("ltv_score") >= 2, lit("S级"))
                .when(col("ltv_score") >= 1, lit("A级"))
                .when(col("ltv_score") >= 0.5, lit("B级"))
                .otherwise(lit("C级"))
            ).withColumn(
                "adaptation_suggestion",
                when(col("ip_type") == "短线爆款", lit("适合短剧、网络电影"))
                .when(col("ip_type") == "长线稳定", lit("适合影视剧、动漫、游戏"))
                .when(col("ip_type") == "波动型", lit("适合短期营销炒作"))
                .otherwise(lit("需持续观察"))
            )
            
            return result
        except Exception as e:
            logger.error(f"创建 ads_capital_ltv 失败: {str(e)}")
            raise

    def create_ads_capital_future_purchasing_power(self, df):
        """资本侧2: ads_capital_future_purchasing_power"""
        try:
            logger.info("开始创建 ads_capital_future_purchasing_power 表...")
            
            df_enriched = df.withColumn(
                "arpu_indicator",
                when(col("numeric_read_count") > 0, col("numeric_popularity") / col("numeric_read_count")).otherwise(lit(0))
            ).withColumn(
                "is_payment_rank",
                when(col("rank_name").rlike("打赏|月票|畅销|VIP"), lit(1)).otherwise(lit(0))
            ).withColumn(
                "rank_number",
                when(col("number").isNotNull(), col("number").cast("double")).otherwise(lit(999))
            ).withColumn(
                "fan_quality_index",
                when((col("is_payment_rank") == 1) & (col("rank_number") <= 50), col("arpu_indicator") * 1.5).otherwise(col("arpu_indicator"))
            ).withColumn(
                "is_high_arpu",
                when((col("arpu_indicator") > 50) & (col("is_payment_rank") == 1), lit(1)).otherwise(lit(0))
            )
            
            result = df_enriched.groupBy(
                "book_id", "title", "author", "category1_name", "gender_type"
            ).agg(
                avg("arpu_indicator").alias("avg_arpu"),
                max("arpu_indicator").alias("max_arpu"),
                avg("fan_quality_index").alias("avg_fan_quality"),
                max("is_payment_rank").alias("has_payment_rank"),
                max("is_high_arpu").alias("is_high_arpu_book"),
                avg("numeric_score").alias("avg_score"),
                avg("numeric_read_count").alias("avg_read_count"),
                avg("numeric_popularity").alias("avg_popularity"),
                count("*").alias("appearance_count")
            ).withColumn(
                "fan_value_score",
                (col("avg_arpu") / 100) * 0.5 + (col("avg_fan_quality") / 100) * 0.3 + (col("avg_score") / 10) * 0.2
            ).withColumn(
                "investment_value_level",
                when(col("fan_value_score") >= 2, lit("S级"))
                .when(col("fan_value_score") >= 1, lit("A级"))
                .when(col("fan_value_score") >= 0.5, lit("B级"))
                .otherwise(lit("C级"))
            ).withColumn(
                "investment_recommendation",
                when((col("is_high_arpu_book") == 1) & (col("avg_score") >= 8.0), lit("强烈推荐-高付费+高质量"))
                .when(col("is_high_arpu_book") == 1, lit("推荐-高付费潜力"))
                .when(col("avg_fan_quality") >= 50, lit("可考虑-粉丝粘性强"))
                .otherwise(lit("观望"))
            )
            
            return result
        except Exception as e:
            logger.error(f"创建 ads_capital_future_purchasing_power 失败: {str(e)}")
            raise

    def create_ads_capital_adaptation_potential(self, df):
        """资本侧3: ads_capital_adaptation_potential"""
        try:
            logger.info("开始创建 ads_capital_adaptation_potential 表...")
            
            window_latest = Window.partitionBy("book_id").orderBy(desc("rank_date"))
            latest = df.withColumn("rn", row_number().over(window_latest)).filter(col("rn") == 1).drop("rn")

            stability_df = df.groupBy("book_id").agg(
                avg("numeric_popularity").alias("avg_pop"),
                stddev("numeric_popularity").alias("std_pop")
            )
            stability_df = stability_df.withColumn(
                "stability_score",
                when(col("avg_pop") > 0, 1 / (1 + (col("std_pop") / col("avg_pop")))).otherwise(lit(0.0))
            )

            category_df = df.groupBy("category1_name", "category2_name").agg(
                avg("numeric_popularity").alias("cat_avg_pop")
            )
            category_stats = category_df.agg(
                min("cat_avg_pop").alias("min_cat_pop"),
                max("cat_avg_pop").alias("max_cat_pop")
            ).collect()[0]
            min_cat = category_stats["min_cat_pop"]
            max_cat = category_stats["max_cat_pop"]
            if max_cat is not None and min_cat is not None and max_cat > min_cat:
                diff_cat = float(max_cat - min_cat)
                min_cat_val = float(min_cat)
                category_df = category_df.withColumn(
                    "category_score",
                    (col("cat_avg_pop") - lit(min_cat_val)) / lit(diff_cat)
                )
            else:
                category_df = category_df.withColumn("category_score", lit(0.0))

            df_ret_base = df.withColumn(
                "raw_retention",
                when(col("numeric_words") > 0, col("numeric_read_count") / (col("numeric_words") + lit(1.0))).otherwise(lit(0.0))
            )
            if df_ret_base.count() > 0:
                p90 = df_ret_base.approxQuantile("raw_retention", [0.9], 0.05)[0]
            else:
                p90 = 0.0

            retention_df = df_ret_base.groupBy("book_id").agg(
                avg("raw_retention").alias("avg_raw_retention")
            )
            if p90 and p90 > 0:
                retention_df = retention_df.withColumn(
                    "retention_score",
                    least(col("avg_raw_retention") / lit(float(p90)), lit(1.0))
                )
            else:
                retention_df = retention_df.withColumn("retention_score", lit(0.0))

            author_df = df.groupBy("author").agg(
                countDistinct("book_id").alias("author_books"),
                spark_sum("numeric_popularity").alias("author_total_pop")
            ).withColumn(
                "author_raw",
                col("author_total_pop") * log10(col("author_books") + lit(1.0))
            )
            author_stats = author_df.agg(
                min("author_raw").alias("min_author_raw"),
                max("author_raw").alias("max_author_raw")
            ).collect()[0]
            min_author = author_stats["min_author_raw"]
            max_author = author_stats["max_author_raw"]
            if max_author is not None and min_author is not None and max_author > min_author:
                diff_author = float(max_author - min_author)
                min_author_val = float(min_author)
                author_df = author_df.withColumn(
                    "author_score",
                    (col("author_raw") - lit(min_author_val)) / lit(diff_author)
                )
            else:
                author_df = author_df.withColumn("author_score", lit(0.0))

            keywords = ["重生", "穿越", "逆袭", "系统", "豪门", "总裁", "电竞", "甜宠", "爽文", "末日", "机甲", "星际", "推理", "刑侦", "悬疑"]
            latest = latest.withColumn("text_all", col("title"))
            hits_col = lit(0)
            for kw in keywords:
                hits_col = hits_col + when(col("text_all").contains(kw), lit(1)).otherwise(lit(0))
            latest = latest.withColumn("keyword_hits", hits_col)
            latest = latest.withColumn(
                "topic_score",
                least(lit(1.0), lit(0.3) + col("keyword_hits") * lit(0.1))
            )

            result = latest.join(
                stability_df.select("book_id", "stability_score"), on="book_id", how="left"
            ).join(
                category_df.select("category1_name", "category2_name", "category_score"),
                on=["category1_name", "category2_name"],
                how="left"
            ).join(
                retention_df.select("book_id", "retention_score"), on="book_id", how="left"
            ).join(
                author_df.select("author", "author_score"), on="author", how="left"
            )

            result = result.fillna({
                "stability_score": 0.0,
                "category_score": 0.0,
                "retention_score": 0.0,
                "author_score": 0.0,
                "topic_score": 0.0
            })
            result = result.withColumn(
                "adaptation_score",
                col("stability_score") * lit(0.3)
                + col("category_score") * lit(0.25)
                + col("retention_score") * lit(0.2)
                + col("author_score") * lit(0.15)
                + col("topic_score") * lit(0.1)
            )
            rank_window = Window.orderBy(desc("adaptation_score"))
            result = result.withColumn("adaptation_rank", dense_rank().over(rank_window))

            result = result.select(
                "book_id",
                "title",
                "author",
                "gender_type",
                "category1_name",
                "category2_name",
                "stability_score",
                "category_score",
                "retention_score",
                "author_score",
                "topic_score",
                "adaptation_score",
                "adaptation_rank"
            )

            logger.info(f"ads_capital_adaptation_potential 表创建完成，共 {result.count()} 条数据")
            return result
        except Exception as e:
            logger.error(f"创建 ads_capital_adaptation_potential 失败: {str(e)}")
            raise

    def save_to_ads(self, df, ads_table_name):
        try:
            self.spark.sql(f"DROP TABLE IF EXISTS {self.hive_database}.{ads_table_name}")
            df.write.mode("overwrite").format("hive").saveAsTable(f"{self.hive_database}.{ads_table_name}")
            logger.info(f"数据成功保存到ADS层表 {self.hive_database}.{ads_table_name}")
            count = self.spark.sql(f"SELECT COUNT(*) as cnt FROM {self.hive_database}.{ads_table_name}").collect()[0]['cnt']
            logger.info(f"验证: ADS层表 {ads_table_name} 共有 {count} 条数据")
            logger.info(f"{ads_table_name} 数据样例:")
            self.spark.sql(f"SELECT * FROM {self.hive_database}.{ads_table_name} LIMIT 3").show(truncate=False)
        except Exception as e:
            logger.error(f"保存数据到ADS层失败: {str(e)}")
            raise

    def run(self):
        try:
            logger.info("=" * 60)
            logger.info("开始执行 DWD -> ADS 特征工程处理（9个ADS表）")
            logger.info("=" * 60)
            self.init_spark()
            dwd_df = self.load_dwd_data()
            dwd_df.cache()
            
            logger.info("【平台侧】")
            self.save_to_ads(self.create_ads_platform_heat(dwd_df), "ads_platform_heat")
            # 同步到 MySQL 供后端使用
            self.save_to_mysql(self.create_ads_platform_heat(dwd_df), "ads_platform_heat")
            
            self.save_to_ads(self.create_ads_platform_ranking_trend(dwd_df), "ads_platform_ranking_trend")
            
            logger.info("【作者侧】")
            self.save_to_ads(self.create_ads_author_reason(dwd_df), "ads_author_reason")
            self.save_to_ads(self.create_ads_author_attenuation_effect(dwd_df), "ads_author_attenuation_effect")
            
            logger.info("【用户侧】")
            self.save_to_ads(self.create_ads_user_layered_recommendation(dwd_df), "ads_user_layered_recommendation")
            self.save_to_ads(self.create_ads_user_avoid_pitfalls(dwd_df), "ads_user_avoid_pitfalls")
            
            logger.info("【资本侧】")
            self.save_to_ads(self.create_ads_capital_ltv(dwd_df), "ads_capital_ltv")
            self.save_to_ads(self.create_ads_capital_future_purchasing_power(dwd_df), "ads_capital_future_purchasing_power")
            self.save_to_ads(self.create_ads_capital_adaptation_potential(dwd_df), "ads_capital_adaptation_potential")
            
            dwd_df.unpersist()
            logger.info("=" * 60)
            logger.info("DWD -> ADS 特征工程处理完成！")
            logger.info("=" * 60)
        except Exception as e:
            logger.error(f"特征工程处理流程失败: {str(e)}")
            raise
        finally:
            if self.spark:
                self.spark.stop()
                logger.info("Spark会话已关闭")

    def save_to_mysql(self, df, table_name):
        """将数据同步到 MySQL"""
        try:
            logger.info(f"正在同步 {table_name} 到 MySQL...")
            # 转换为 Pandas DataFrame
            pdf = df.toPandas()
            
            # 写入 MySQL (使用 replace 模式确保无重复)
            # 注意：这会重建表结构，如果原本有特殊索引可能会丢失，但在开发/分析阶段通常可接受
            # 或者使用 append 配合 truncate
            pdf.to_sql(name=table_name, con=self.mysql_engine, if_exists='replace', index=False)
            
            logger.info(f"成功同步 {len(pdf)} 条数据到 MySQL表 {table_name}")
        except Exception as e:
            logger.error(f"同步到 MySQL 失败: {str(e)}")
            # 不阻断主流程，仅记录错误
            pass

if __name__ == "__main__":
    processor = DWDToADSProcessor()
    processor.run()
