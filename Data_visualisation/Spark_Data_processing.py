"""
*@BelongsProject: Python
*@BelongsPackage:
*@Author: 程序员Eighteen
*@CreateTime: 2025-12-16  11:09
*@Description: 使用spark SQL 对数据进行处理 - ODS层到DWD层的数据清理
*@Version: 1.0
"""

from pyspark.sql import SparkSession
from pyspark.sql.functions import (
    col, when, lit, regexp_replace, avg, current_date,
    log10, min as spark_min, max as spark_max, lag, datediff,
    row_number, desc, coalesce, month
)
from pyspark.sql.window import Window
from pyspark.sql.types import *
import logging
from functools import reduce

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class ODSToDWDProcessor:
    """ODS层到DWD层的数据清理处理 - 引入生命周期与动力学模型"""

    def __init__(self, hive_database="hive_QimaoScraper"):
        """
        初始化配置
        :param hive_database: Hive数据库名称
        """
        self.hive_database = hive_database
        self.spark = None

    def init_spark(self):
        """初始化Spark会话"""
        try:
            self.spark = SparkSession.builder \
                .appName("ODS_to_DWD_Processing_Advanced") \
                .config("spark.sql.warehouse.dir", "/user/hive/warehouse") \
                .config("hive.metastore.uris", "thrift://localhost:9083") \
                .enableHiveSupport() \
                .getOrCreate()

            logger.info("Spark会话初始化成功")
            return self.spark
        except Exception as e:
            logger.error(f"Spark会话初始化失败: {str(e)}")
            raise

    def load_ods_data(self, ods_table="ods_novel_data"):
        """
        从ODS层加载数据
        :param ods_table: ODS层表名
        :return: DataFrame
        """
        try:
            df = self.spark.table(f"{self.hive_database}.{ods_table}")
            logger.info(f"从ODS层加载数据成功，共 {df.count()} 条数据")
            return df
        except Exception as e:
            logger.error(f"加载ODS数据失败: {str(e)}")
            raise

    def convert_to_numeric(self, value_col):
        """
        将带有"万"、"亿"单位的字符串转换为数值
        :param value_col: 列名
        :return: 转换后的数值列
        """
        return when(col(value_col).contains("亿"), 
                   regexp_replace(col(value_col), "亿", "").cast("double") * 100000000) \
              .when(col(value_col).contains("万"), 
                   regexp_replace(col(value_col), "万", "").cast("double") * 10000) \
              .otherwise(col(value_col).cast("double"))
    
    def clean_basic_data(self, df):
        """
        基础数据清理：去空、去脏、数值化
        """
        try:
            logger.info("开始基础数据清理...")
            
            columns_to_keep = []
            for col_name in df.columns:
                non_null_count = df.filter(col(col_name).isNotNull()).count()
                if non_null_count > 0:
                    columns_to_keep.append(col_name)
            df = df.select(columns_to_keep)
            if "intro" in df.columns:
                df = df.drop("intro")
            
            key_fields = ['book_id', 'title', 'author']
            df = df.filter(
                reduce(lambda x, y: x & y, [col(c).isNotNull() for c in key_fields])
            )
            
            # 3. 过滤脏数据 (URL book_id, 无效日期, 无效标题)
            df = df.filter(~col("book_id").rlike("^https?://")) \
                   .filter(col("rank_date").rlike(r"^\d{4}-\d{2}-\d{2}$")) \
                   .filter(~col("title").isin("0", "1"))

            # 4. 字段逻辑映射
            if "status" in df.columns:
                df = df.withColumn("status", 
                                 when(col("status") == "0", lit("连载中"))
                                 .when(col("status") == "1", lit("已完结"))
                                 .otherwise(col("status")))

            df = df.withColumn("numeric_popularity", self.convert_to_numeric("popularity"))
            df = df.withColumn("numeric_read_count", self.convert_to_numeric("read_count"))
            
            df = df.withColumn("numeric_score", 
                             when(col("score").isNotNull(), col("score").cast("double"))
                             .otherwise(lit(None)))
            
            df = df.withColumn("numeric_words", 
                             when(col("words_num").contains("万字"), 
                                 regexp_replace(col("words_num"), "万字", "").cast("double") * 10000)
                             .when(col("words_num").contains("字"), 
                                 regexp_replace(col("words_num"), "字", "").cast("double"))
                             .otherwise(col("words_num").cast("double")))

            df = df.withColumn(
                "numeric_number",
                when(
                    col("number").isNull(), 
                    lit(None).cast("double")
                ).otherwise(
                    when(col("unit").contains("亿"), col("number").cast("double") * 100000000)
                    .when(col("unit").contains("万"), col("number").cast("double") * 10000)
                    .otherwise(col("number").cast("double"))
                )
            )

            if "numeric_popularity" in df.columns:
                bounds = df.approxQuantile("numeric_popularity", [0.01, 0.99], 0.05)
                if len(bounds) == 2:
                    lower, upper = bounds[0], bounds[1]
                    df = df.withColumn(
                        "numeric_popularity",
                        when(col("numeric_popularity") < lower, lower)
                        .when(col("numeric_popularity") > upper, upper)
                        .otherwise(col("numeric_popularity"))
                    )
                    logger.info(f"已处理 numeric_popularity 异常值，阈值: [{lower}, {upper}]")

            if "numeric_read_count" in df.columns:
                bounds_read = df.approxQuantile("numeric_read_count", [0.01, 0.99], 0.05)
                if len(bounds_read) == 2:
                    lower_r, upper_r = bounds_read[0], bounds_read[1]
                    df = df.withColumn(
                        "numeric_read_count",
                        when(col("numeric_read_count") < lower_r, lower_r)
                        .when(col("numeric_read_count") > upper_r, upper_r)
                        .otherwise(col("numeric_read_count"))
                    )
                    logger.info(f"已处理 numeric_read_count 异常值，阈值: [{lower_r}, {upper_r}]")

            # 根据 book_id 和 rank_name 去重，保留最新记录
            if "rank_date" in df.columns:
                window_spec = Window.partitionBy("book_id", "rank_name", "rank_date").orderBy(desc("updated_at"), desc("created_at"))
                df = df.withColumn("rn", row_number().over(window_spec)) \
                       .filter(col("rn") == 1) \
                       .drop("rn")

            df = df.fillna({
                "numeric_popularity": 0,
                "numeric_read_count": 0,
                "numeric_score": 0,
                "numeric_words": 0,
                "numeric_number": 0,
                "category1_name": "未知",
                "category2_name": "未知",
                "status": "未知",
                "rank_name": "未知"
            })
            
            logger.info("基础数据清理完成")
            return df
        except Exception as e:
            logger.error(f"基础清理失败: {str(e)}")
            raise

    def compute_advanced_metrics(self, df):
        """
        计算高级指标：度量层 + 动力学层
        """
        try:
            logger.info("开始计算高级指标 (度量层 + 动力学层)...")
            
            # === 1. 度量层 (Metric Layer) ===
            
            # 1.1 对数压缩 (Log Compression) - 抑制头部效应
            # Log10(x + 1) 防止 log(0)
            df = df.withColumn("log_popularity", log10(col("numeric_popularity") + 1))
            df = df.withColumn("log_read_count", log10(col("numeric_read_count") + 1))
            
            # 1.2 复合热度指数 (Heat Index)
            # 简单加权模型：50% 热度 + 30% 阅读量 + 20% 评分 (归一化后)
            # 注意：这里简化处理，实际归一化最好按日进行，但为简化计算直接用 Log 值加权
            df = df.withColumn("heat_index", 
                               (col("log_popularity") * 0.5) + 
                               (col("log_read_count") * 0.3) + 
                               (col("numeric_score") * 0.2))

            # === 2. 动力学层 (Dynamics Layer) ===
            
            # 窗口定义：按书分组，按日期排序
            book_window = Window.partitionBy("book_id").orderBy("rank_date")
            
            # 2.1 生命周期定位
            # 计算每本书的首次上榜日期 (First Appearance)
            df = df.withColumn("first_rank_date", spark_min("rank_date").over(Window.partitionBy("book_id")))
            
            # 计算生命周期天数 (Lifecycle Days): 当前日期 - 首次日期
            df = df.withColumn("lifecycle_days", datediff(col("rank_date"), col("first_rank_date")))
            
            # 2.2 变化率 (Velocity / Growth)
            # 获取前一天的热度
            df = df.withColumn("prev_popularity", lag("numeric_popularity", 1).over(book_window))
            df = df.withColumn("prev_read_count", lag("numeric_read_count", 1).over(book_window))
            
            # 计算热度差值 (Diff)
            # 如果没有前一天的数据，应当用 0 作为基准，而不是使用当前值（否则会导致首条记录差值为0）
            df = df.withColumn("popularity_diff", col("numeric_popularity") - coalesce(col("prev_popularity"), lit(0)))
            
            # 计算热度增长率 (Growth Rate): (Today - Yesterday) / Yesterday
            # 处理分母为0的情况
            df = df.withColumn("popularity_growth_rate", 
                               when(col("prev_popularity") > 0, 
                                    col("popularity_diff") / col("prev_popularity"))
                               .otherwise(0.0))
            
            # 2.3 加速度 (Acceleration)
            # 获取前一天的热度差值
            df = df.withColumn("prev_popularity_diff", lag("popularity_diff", 1).over(book_window))
            
            # 加速度 = 今天增量 - 昨天增量
            df = df.withColumn("popularity_acceleration", 
                               col("popularity_diff") - coalesce(col("prev_popularity_diff"), lit(0)))
            
            # 2.4 累计热度 (Integral) - 资本侧关注
            df = df.withColumn("total_heat_integral", 
                               avg("numeric_popularity").over(Window.partitionBy("book_id")) * col("lifecycle_days"))

            # 2.5 标记新书/冷启动 (用户指定：9月和10月出的书)
            # 使用 first_rank_date 的月份进行判断
            df = df.withColumn("is_new_book", 
                               when(month(col("first_rank_date")).isin(9, 10), 1)
                               .otherwise(0))
            
            logger.info("高级指标计算完成")
            return df
            
        except Exception as e:
            logger.error(f"高级指标计算失败: {str(e)}")
            raise

    def save_to_dwd(self, df, dwd_table="dwd_novel_data"):
        """
        保存数据到DWD层
        :param df: 清理后的DataFrame
        :param dwd_table: DWD层表名
        """
        try:
            # 删除已存在的表
            self.spark.sql(f"DROP TABLE IF EXISTS {self.hive_database}.{dwd_table}")
            
            # 保存为Hive表
            df.write \
                .mode("overwrite") \
                .format("hive") \
                .saveAsTable(f"{self.hive_database}.{dwd_table}")
            
            logger.info(f"数据成功保存到DWD层表 {self.hive_database}.{dwd_table}")
            
            # 验证数据
            count = self.spark.sql(f"SELECT COUNT(*) as cnt FROM {self.hive_database}.{dwd_table}").collect()[0]['cnt']
            logger.info(f"验证: DWD层表 {dwd_table} 共有 {count} 条数据")
            
            # 显示数据样例
            logger.info("数据样例:")
            self.spark.sql(f"SELECT * FROM {self.hive_database}.{dwd_table} LIMIT 5").show()
            
        except Exception as e:
            logger.error(f"保存数据到DWD层失败: {str(e)}")
            raise

    def run(self):
        """执行完整的ODS -> DWD 流程"""
        try:
            self.init_spark()
            
            # 1. 加载
            ods_df = self.load_ods_data()
            
            # 2. 基础清洗
            basic_df = self.clean_basic_data(ods_df)
            
            # 3. 高级建模
            final_df = self.compute_advanced_metrics(basic_df)
            
            # 4. 保存
            self.save_to_dwd(final_df)
            
        except Exception as e:
            logger.error(f"处理流程异常: {str(e)}")
        finally:
            if self.spark:
                self.spark.stop()


if __name__ == "__main__":
    # 创建处理器实例并执行
    processor = ODSToDWDProcessor()
    processor.run()
