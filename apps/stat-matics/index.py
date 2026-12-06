import io
import json
import os
from typing import Any

from flask import Flask, Response, jsonify, render_template, request
import numpy as np
import pandas as pd

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "dev-secret-change-in-prod")

MAX_FILE_SIZE_BYTES = 25 * 1024 * 1024  # 25 MB
app.config["MAX_CONTENT_LENGTH"] = MAX_FILE_SIZE_BYTES

_STATE: dict[str, Any] = {
    "report": None,
    "df": None,
}


def _clean_float(value: Any, decimals: int = 6) -> float | None:
  if value is None or pd.isna(value) or np.isinf(value):
    return None
  return round(float(value), decimals)


def _compute_numeric_stats(df: pd.DataFrame) -> list[dict[str, Any]]:
  numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
  stats_list: list[dict[str, Any]] = []

  for col in numeric_cols:
    series = df[col]
    valid = series.dropna()
    n_valid = len(valid)

    mean_val = float(valid.mean()) if n_valid > 0 else None
    median_val = float(valid.median()) if n_valid > 0 else None
    std_val = float(valid.std(ddof=1)) if n_valid > 1 else None
    min_val = float(valid.min()) if n_valid > 0 else None
    max_val = float(valid.max()) if n_valid > 0 else None
    q25_val = float(valid.quantile(0.25)) if n_valid > 0 else None
    q75_val = float(valid.quantile(0.75)) if n_valid > 0 else None

    iqr_val = (
        (q75_val - q25_val)
        if (q25_val is not None and q75_val is not None)
        else None
    )

    cv_pct = (
        (std_val / mean_val) * 100.0
        if (std_val is not None and mean_val is not None and mean_val != 0)
        else None
    )

    skew_val = float(valid.skew()) if n_valid > 2 else None
    kurt_val = float(valid.kurt()) if n_valid > 3 else None

    if iqr_val is not None and q25_val is not None and q75_val is not None:
      lower_fence = q25_val - 1.5 * iqr_val
      upper_fence = q75_val + 1.5 * iqr_val
      outliers_count = int(((valid < lower_fence) | (valid > upper_fence)).sum())
    else:
      outliers_count = 0

    stats_list.append({
        "column": str(col),
        "count": int(n_valid),
        "missing": int(series.isna().sum()),
        "mean": _clean_float(mean_val),
        "median": _clean_float(median_val),
        "std": _clean_float(std_val),
        "cv_pct": _clean_float(cv_pct, 2),
        "min": _clean_float(min_val),
        "q25": _clean_float(q25_val),
        "q75": _clean_float(q75_val),
        "iqr": _clean_float(iqr_val),
        "max": _clean_float(max_val),
        "skew": _clean_float(skew_val, 4),
        "kurtosis": _clean_float(kurt_val, 4),
        "outliers": outliers_count,
    })

  return stats_list


def _compute_histograms(df: pd.DataFrame, bins: int = 10) -> dict[str, dict[str, Any]]:
  numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
  histograms: dict[str, dict[str, Any]] = {}

  for col in numeric_cols:
    valid = df[col].dropna().to_numpy(dtype=float)
    if valid.size == 0:
      continue
    if np.all(valid == valid[0]):
      histograms[str(col)] = {
          "labels": [f"{_clean_float(valid[0], 2)}"],
          "counts": [int(valid.size)],
      }
      continue

    counts, edges = np.histogram(valid, bins=bins)
    labels = [
        f"{_clean_float(edges[i], 2)} to {_clean_float(edges[i + 1], 2)}"
        for i in range(len(counts))
    ]
    histograms[str(col)] = {
        "labels": labels,
        "counts": [int(c) for c in counts],
    }

  return histograms


def _compute_correlation(df: pd.DataFrame) -> dict[str, Any]:
  num_df = df.select_dtypes(include=[np.number])
  if num_df.shape[1] < 2:
    return {"columns": [], "matrix": []}

  corr = num_df.corr(method="pearson")
  cols = [str(c) for c in corr.columns]
  matrix: list[list[float | None]] = []
  for r in corr.index:
    row_vals = [_clean_float(corr.loc[r, c], 4) for c in corr.columns]
    matrix.append(row_vals)

  return {"columns": cols, "matrix": matrix}


def _compute_categorical_frequencies(df: pd.DataFrame, top_n: int = 12) -> dict[str, list[dict[str, Any]]]:
  cat_cols = [
      str(c) for c in df.columns if not pd.api.types.is_numeric_dtype(df[c])
  ]
  freqs: dict[str, list[dict[str, Any]]] = {}
  total_rows = max(len(df), 1)

  for col in cat_cols:
    vc = df[col].fillna("<Missing>").astype(str).value_counts().head(top_n)
    freqs[col] = [
        {
            "value": str(idx),
            "count": int(cnt),
            "pct": round((int(cnt) / total_rows) * 100, 2),
        }
        for idx, cnt in vc.items()
    ]
  return freqs


def _compute_group_by(df: pd.DataFrame) -> dict[str, Any]:
  cat_cols = [
      str(c)
      for c in df.columns
      if not pd.api.types.is_numeric_dtype(df[c])
      and 1 < int(df[c].nunique(dropna=True)) <= 25
  ]
  num_cols = [str(c) for c in df.select_dtypes(include=[np.number]).columns]

  by_col: dict[str, list[dict[str, Any]]] = {}
  for gcol in cat_cols:
    grouped_rows: list[dict[str, Any]] = []
    for gval, gdf in df.groupby(gcol, dropna=False):
      label = "<Missing>" if pd.isna(gval) else str(gval)
      entry: dict[str, Any] = {"group": label, "rows": int(len(gdf))}
      for ncol in num_cols:
        s = gdf[ncol].dropna()
        entry[f"{ncol}__mean"] = _clean_float(s.mean()) if not s.empty else None
        entry[f"{ncol}__median"] = _clean_float(s.median()) if not s.empty else None
        entry[f"{ncol}__sum"] = _clean_float(s.sum()) if not s.empty else None
      grouped_rows.append(entry)
    by_col[gcol] = grouped_rows

  return {
      "group_columns": cat_cols,
      "numeric_columns": num_cols,
      "data": by_col,
  }


def _generate_data_quality_insights(
    df: pd.DataFrame,
    numeric_stats: list[dict[str, Any]],
    duplicate_rows: int,
) -> list[dict[str, str]]:
  insights: list[dict[str, str]] = []
  n_rows = len(df)

  if duplicate_rows > 0:
    insights.append({
        "level": "warn",
        "text": f"{duplicate_rows:,} duplicate rows detected ({round(duplicate_rows / max(n_rows, 1) * 100, 1)}% of dataset).",
    })

  for col in df.columns:
    miss_pct = float(df[col].isna().mean() * 100)
    if miss_pct >= 20.0:
      insights.append({
          "level": "warn",
          "text": f"Column '{col}' has {miss_pct:.1f}% missing values.",
      })
    if n_rows > 10 and int(df[col].nunique(dropna=True)) == n_rows:
      insights.append({
          "level": "info",
          "text": f"Column '{col}' has 100% unique values (likely an identifier/key).",
      })

  for s in numeric_stats:
    if s["std"] == 0:
      insights.append({
          "level": "warn",
          "text": f"Numeric column '{s['column']}' has zero variance (constant value).",
      })
    elif s["skew"] is not None and abs(s["skew"]) > 1.0:
      direction = "right-skewed" if s["skew"] > 0 else "left-skewed"
      insights.append({
          "level": "info",
          "text": f"'{s['column']}' is strongly {direction} (skew = {s['skew']}). Consider median/IQR over mean.",
      })

  if not insights:
    insights.append({
        "level": "clean",
        "text": "No major data quality anomalies detected. Completeness and variance look healthy.",
    })
  return insights


def _df_to_json_records(sub_df: pd.DataFrame) -> list[dict[str, Any]]:
  clean_df = sub_df.copy()
  clean_df.columns = [str(c) for c in clean_df.columns]
  clean_df = clean_df.where(pd.notna(clean_df), None)
  return clean_df.to_dict(orient="records")


@app.errorhandler(413)
def file_too_large(_exc):
  return jsonify({"detail": "File exceeds the 25 MB size limit."}), 413


@app.get("/")
def home():
  return render_template("index.html")


@app.post("/api/analyze")
def analyze_csv():
  if "file" not in request.files:
    return jsonify({"detail": "No file part in the request."}), 400

  file = request.files["file"]
  filename = file.filename or ""

  if not filename or not filename.lower().endswith(".csv"):
    return jsonify({"detail": "Please upload a .csv file."}), 400

  raw_bytes = file.read()
  if not raw_bytes:
    return jsonify({"detail": "The uploaded CSV file is empty."}), 400

  try:
    df = pd.read_csv(io.BytesIO(raw_bytes))
  except Exception as exc:
    return jsonify({"detail": f"Unable to parse CSV file: {exc}"}), 400

  if df.empty:
    return jsonify({"detail": "The CSV contains no rows."}), 400

  df.columns = [str(c) for c in df.columns]
  numeric_stats = _compute_numeric_stats(df)
  total_cells = int(df.shape[0] * df.shape[1])
  total_missing = int(df.isna().sum().sum())
  duplicate_rows = int(df.duplicated().sum())

  column_overview = [
      {
          "column": col,
          "dtype": str(df[col].dtype),
          "missing": int(df[col].isna().sum()),
          "missing_pct": round(float(df[col].isna().mean() * 100), 2) if len(df) else 0.0,
          "unique": int(df[col].nunique(dropna=True)),
      }
      for col in df.columns
  ]

  report = {
      "filename": filename,
      "file_size_kb": round(len(raw_bytes) / 1024, 1),
      "rows": int(df.shape[0]),
      "columns": int(df.shape[1]),
      "numeric_column_count": len(numeric_stats),
      "duplicate_rows": duplicate_rows,
      "total_missing": total_missing,
      "completeness_pct": round(((total_cells - total_missing) / total_cells) * 100, 2)
      if total_cells
      else 100.0,
      "insights": _generate_data_quality_insights(df, numeric_stats, duplicate_rows),
      "numeric_stats": numeric_stats,
      "column_overview": column_overview,
      "correlation": _compute_correlation(df),
      "histograms": _compute_histograms(df, bins=10),
      "categorical_frequencies": _compute_categorical_frequencies(df, top_n=12),
      "group_by": _compute_group_by(df),
      "preview_headers": list(df.columns),
      "preview_rows": _df_to_json_records(df.head(25)),
  }

  _STATE["report"] = report
  _STATE["df"] = df
  return jsonify(report)


@app.get("/api/scatter")
def get_scatter():
  df: pd.DataFrame | None = _STATE.get("df")
  if df is None:
    return jsonify({"detail": "No CSV dataset has been analyzed yet."}), 404

  x_col = request.args.get("x", "")
  y_col = request.args.get("y", "")
  if x_col not in df.columns or y_col not in df.columns:
    return jsonify({"detail": "Invalid X or Y column specified."}), 400

  pair_df = df[[x_col, y_col]].dropna()
  if len(pair_df) < 2:
    return jsonify({"points": [], "regression": None})

  # Sample up to 1,500 points for smooth browser rendering
  if len(pair_df) > 1500:
    pair_df = pair_df.sample(n=1500, random_state=42)

  x_vals = pair_df[x_col].to_numpy(dtype=float)
  y_vals = pair_df[y_col].to_numpy(dtype=float)

  slope, intercept = np.polyfit(x_vals, y_vals, 1)
  y_pred = slope * x_vals + intercept
  ss_res = float(np.sum((y_vals - y_pred) ** 2))
  ss_tot = float(np.sum((y_vals - np.mean(y_vals)) ** 2))
  r_squared = 1.0 - (ss_res / ss_tot) if ss_tot != 0 else 0.0

  x_min, x_max = float(np.min(x_vals)), float(np.max(x_vals))
  trendline = [
      {"x": _clean_float(x_min), "y": _clean_float(slope * x_min + intercept)},
      {"x": _clean_float(x_max), "y": _clean_float(slope * x_max + intercept)},
  ]

  points = [
      {"x": _clean_float(xv), "y": _clean_float(yv)}
      for xv, yv in zip(x_vals, y_vals)
  ]

  return jsonify({
      "x_col": x_col,
      "y_col": y_col,
      "points": points,
      "regression": {
          "slope": _clean_float(slope, 4),
          "intercept": _clean_float(intercept, 4),
          "r_squared": _clean_float(r_squared, 4),
          "trendline": trendline,
      },
  })


@app.get("/api/rows")
def get_rows():
  df: pd.DataFrame | None = _STATE.get("df")
  report: dict[str, Any] | None = _STATE.get("report")
  if df is None or report is None:
    return jsonify({"detail": "No CSV dataset has been analyzed yet."}), 404

  search_q = (request.args.get("q") or "").strip().lower()
  try:
    offset = max(0, int(request.args.get("offset", 0)))
  except ValueError:
    offset = 0

  limit_param = request.args.get("limit", "all").strip().lower()
  filtered_df = df

  if search_q:
    mask = pd.Series(False, index=filtered_df.index)
    for col in filtered_df.columns:
      col_str = filtered_df[col].fillna("").astype(str).str.lower()
      mask = mask | col_str.str.contains(search_q, regex=False)
    filtered_df = filtered_df[mask]

  matched_total = int(len(filtered_df))
  sliced_df = filtered_df.iloc[offset:]
  if limit_param != "all":
    try:
      limit_val = max(1, int(limit_param))
      sliced_df = sliced_df.iloc[:limit_val]
    except ValueError:
      pass

  return jsonify({
      "filename": report["filename"],
      "headers": list(df.columns),
      "total_dataset_rows": int(len(df)),
      "matched_rows": matched_total,
      "returned_rows": int(len(sliced_df)),
      "offset": offset,
      "rows": _df_to_json_records(sliced_df),
  })


@app.get("/api/export/rows")
def export_filtered_rows():
  df: pd.DataFrame | None = _STATE.get("df")
  if df is None:
    return jsonify({"detail": "No dataset available to export."}), 404

  search_q = (request.args.get("q") or "").strip().lower()
  filtered_df = df
  if search_q:
    mask = pd.Series(False, index=filtered_df.index)
    for col in filtered_df.columns:
      col_str = filtered_df[col].fillna("").astype(str).str.lower()
      mask = mask | col_str.str.contains(search_q, regex=False)
    filtered_df = filtered_df[mask]

  csv_buf = io.StringIO()
  filtered_df.to_csv(csv_buf, index=False)
  return Response(
      csv_buf.getvalue(),
      mimetype="text/csv",
      headers={"Content-Disposition": 'attachment; filename="filtered_dataset_rows.csv"'},
  )


@app.get("/api/export/json")
def export_json():
  report = _STATE.get("report")
  if not report:
    return jsonify({"detail": "No analyzed dataset available to export."}), 404

  payload = json.dumps(report, indent=2)
  return Response(
      payload,
      mimetype="application/json",
      headers={"Content-Disposition": 'attachment; filename="csv_statistics_report.json"'},
  )


@app.get("/api/export/csv")
def export_csv():
  report = _STATE.get("report")
  if not report or not report.get("numeric_stats"):
    return jsonify({"detail": "No numeric statistics available to export."}), 404

  stats_df = pd.DataFrame(report["numeric_stats"])
  csv_buf = io.StringIO()
  stats_df.to_csv(csv_buf, index=False)

  return Response(
      csv_buf.getvalue(),
      mimetype="text/csv",
      headers={"Content-Disposition": 'attachment; filename="numeric_column_stats.csv"'},
  )


# if __name__ == "__main__":
#   app.run(debug=True)