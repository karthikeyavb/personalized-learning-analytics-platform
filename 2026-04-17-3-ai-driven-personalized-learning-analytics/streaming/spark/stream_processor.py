import os

from pyspark.sql import SparkSession
from pyspark.sql.functions import col, expr, from_json, to_json, struct, when
from pyspark.sql.types import IntegerType, StringType, StructField, StructType


bootstrap = os.getenv("KAFKA_BOOTSTRAP", "kafka:9092")
input_topic = os.getenv("ACTIVITY_TOPIC", "student-activity")
output_topic = os.getenv("ALERT_TOPIC", "student-alerts")

spark = (
    SparkSession.builder.appName("LearningAnalyticsSpark")
    .config("spark.sql.shuffle.partitions", "2")
    .getOrCreate()
)
spark.sparkContext.setLogLevel("WARN")

schema = StructType(
    [
        StructField("student_id", IntegerType(), False),
        StructField("course_id", IntegerType(), False),
        StructField("event_type", StringType(), False),
        StructField("duration_seconds", IntegerType(), True),
        StructField("clicks", IntegerType(), True),
        StructField("score", IntegerType(), True),
        StructField("event_time", StringType(), False),
    ]
)

raw = (
    spark.readStream.format("kafka")
    .option("kafka.bootstrap.servers", bootstrap)
    .option("subscribe", input_topic)
    .option("startingOffsets", "latest")
    .load()
)

parsed = raw.selectExpr("CAST(value AS STRING) AS json_payload").select(from_json(col("json_payload"), schema).alias("data")).select("data.*")

alerts = parsed.withColumn(
    "risk_level",
    when((col("score") < 60) | (col("duration_seconds") < 180), "high")
    .when((col("score") < 75) | (col("duration_seconds") < 360), "medium")
    .otherwise("low"),
).withColumn(
    "alert_message",
    expr(
        "CASE WHEN risk_level = 'high' THEN 'Immediate intervention suggested due to low engagement or score.' "
        "WHEN risk_level = 'medium' THEN 'Monitor this learner for support during the next session.' "
        "ELSE 'Learner is currently on track.' END"
    ),
)

output = alerts.select(
    to_json(
        struct(
            "student_id",
            "course_id",
            "event_type",
            "duration_seconds",
            "clicks",
            "score",
            "event_time",
            "risk_level",
            "alert_message",
        )
    ).alias("value")
)

query = (
    output.writeStream.format("kafka")
    .option("kafka.bootstrap.servers", bootstrap)
    .option("topic", output_topic)
    .option("checkpointLocation", "/tmp/spark-checkpoints/learning-alerts")
    .start()
)

query.awaitTermination()
