from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from fastapi import FastAPI
from pydantic import BaseModel
from sklearn.cluster import KMeans
from sklearn.ensemble import RandomForestRegressor
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
MODEL_DIR = BASE_DIR / "models"
MODEL_DIR.mkdir(parents=True, exist_ok=True)

app = FastAPI(title="Learning Analytics ML Service", version="1.0.0")


class EventFeatures(BaseModel):
    student_id: int
    course_id: int
    total_time_spent: float
    clicks: int
    assessment_score: float


def load_frames() -> tuple[pd.DataFrame, pd.DataFrame]:
    students = pd.read_csv(DATA_DIR / "student_metrics.csv")
    courses = pd.read_csv(DATA_DIR / "courses.csv")
    return students, courses


def train_models() -> dict:
    students, courses = load_frames()

    feature_cols = ["total_time_spent", "clicks", "engagement_score", "progress"]
    X = students[feature_cols]
    y = students["future_score"]

    regressor = RandomForestRegressor(n_estimators=120, random_state=42)
    regressor.fit(X, y)
    joblib.dump(regressor, MODEL_DIR / "performance.joblib")

    kmeans = KMeans(n_clusters=3, random_state=42, n_init="auto")
    students["cluster"] = kmeans.fit_predict(students[["total_time_spent", "clicks", "average_score"]])
    joblib.dump(kmeans, MODEL_DIR / "clusters.joblib")

    tfidf = TfidfVectorizer()
    course_vectors = tfidf.fit_transform(courses["tags"].fillna("") + " " + courses["description"].fillna(""))
    joblib.dump(tfidf, MODEL_DIR / "tfidf.joblib")
    joblib.dump(course_vectors, MODEL_DIR / "course_vectors.joblib")

    students.to_csv(DATA_DIR / "student_metrics_enriched.csv", index=False)
    return {
        "trained_rows": len(students),
        "courses_indexed": len(courses),
        "feature_columns": feature_cols,
    }


def ensure_models() -> None:
    required = [
        MODEL_DIR / "performance.joblib",
        MODEL_DIR / "clusters.joblib",
        MODEL_DIR / "tfidf.joblib",
        MODEL_DIR / "course_vectors.joblib",
    ]
    if not all(path.exists() for path in required):
        train_models()


def predict_score(total_time_spent: float, clicks: int, engagement_score: float, progress: float) -> float:
    ensure_models()
    regressor = joblib.load(MODEL_DIR / "performance.joblib")
    score = regressor.predict([[total_time_spent, clicks, engagement_score, progress]])[0]
    return round(float(score), 2)


def predict_cluster(total_time_spent: float, clicks: int, average_score: float) -> str:
    ensure_models()
    clusters = joblib.load(MODEL_DIR / "clusters.joblib")
    raw_label = int(clusters.predict([[total_time_spent, clicks, average_score]])[0])
    return {0: "steady", 1: "focused", 2: "needs_support"}.get(raw_label, "steady")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/train")
def train():
    return train_models()


@app.post("/predict/performance")
def predict_performance(payload: EventFeatures):
    engagement_score = min(100, payload.total_time_spent + payload.clicks * 0.5)
    progress = min(100, payload.total_time_spent)
    predicted = predict_score(payload.total_time_spent, payload.clicks, engagement_score, progress)
    cluster_label = predict_cluster(payload.total_time_spent, payload.clicks, payload.assessment_score)
    risk_level = "high" if predicted < 60 else "medium" if predicted < 75 else "low"
    return {
        "student_id": payload.student_id,
        "course_id": payload.course_id,
        "predicted_score": predicted,
        "cluster_label": cluster_label,
        "risk_level": risk_level,
    }


@app.get("/students/{student_id}/summary")
def student_summary(student_id: int):
    students, _ = load_frames()
    student_rows = students[students["student_id"] == student_id]
    if student_rows.empty:
        return {"student_id": student_id, "predicted_score": 0, "cluster_label": "steady", "risk_level": "low"}
    latest = student_rows.sort_values("metric_date").iloc[-1]
    predicted = predict_score(latest.total_time_spent, int(latest.clicks), latest.engagement_score, latest.progress)
    cluster_label = predict_cluster(latest.total_time_spent, int(latest.clicks), latest.average_score)
    risk_level = "high" if predicted < 60 else "medium" if predicted < 75 else "low"
    return {
        "student_id": student_id,
        "predicted_score": predicted,
        "cluster_label": cluster_label,
        "risk_level": risk_level,
        "learning_trend": student_rows[["metric_date", "average_score"]].to_dict(orient="records"),
    }


@app.post("/recommendations/{student_id}")
def recommend(student_id: int):
    ensure_models()
    students, courses = load_frames()
    tfidf = joblib.load(MODEL_DIR / "tfidf.joblib")
    course_vectors = joblib.load(MODEL_DIR / "course_vectors.joblib")

    student_rows = students[students["student_id"] == student_id]
    preferred_subject = student_rows["preferred_subject"].mode().iloc[0] if not student_rows.empty else "Mathematics"

    peer_scores = (
        students.groupby(["student_id", "course_id"])["average_score"]
        .mean()
        .reset_index()
        .pivot(index="student_id", columns="course_id", values="average_score")
        .fillna(0)
    )
    if student_id not in peer_scores.index:
        peer_scores.loc[student_id] = 0
    similarity = cosine_similarity(peer_scores)
    similarity_df = pd.DataFrame(similarity, index=peer_scores.index, columns=peer_scores.index)
    nearest_peers = similarity_df.loc[student_id].sort_values(ascending=False).head(3).index.tolist()
    peer_pref = students[students["student_id"].isin(nearest_peers)]["course_id"].value_counts()

    content_query = tfidf.transform([preferred_subject + " adaptive practice analytics"])
    content_scores = cosine_similarity(content_query, course_vectors).flatten()

    recommendations = []
    enrolled = set(student_rows["course_id"].tolist())
    for idx, course in courses.iterrows():
        if int(course["id"]) in enrolled:
            continue
        collab_score = float(peer_pref.get(int(course["id"]), 0))
        content_score = float(content_scores[idx])
        hybrid_score = round((collab_score * 0.6) + (content_score * 100 * 0.4), 2)
        recommendations.append(
            {
                "course_id": int(course["id"]),
                "score": hybrid_score,
                "reason": f"Matched to {preferred_subject} interests and peer success patterns.",
                "path_stage": "next_best_action" if hybrid_score > 40 else "stretch_goal",
            }
        )
    recommendations = sorted(recommendations, key=lambda item: item["score"], reverse=True)[:5]
    return {"student_id": student_id, "recommendations": recommendations}
