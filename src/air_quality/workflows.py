"""End-to-end workflow assembling the base Air Quality pipeline."""

from dataclasses import dataclass, field

import numpy as np
from sklearn.feature_selection import RFE
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import GroupKFold, cross_val_score
from sklearn.pipeline import Pipeline

from air_quality import data, evaluation, features
from air_quality.transformers import AirQualityCleaner

DEFAULT_COLUMNS = [
    "city",
    "date",
    "hour",
    "site_latitude",
    "site_longitude",
    "pm2_5",
    "sulphurdioxide_so2_column_number_density",
    "carbonmonoxide_co_column_number_density",
    "nitrogendioxide_no2_column_number_density",
    "formaldehyde_tropospheric_hcho_column_number_density",
    "uvaerosolindex_absorbing_aerosol_index",
    "ozone_o3_column_number_density",
    "uvaerosollayerheight_aerosol_height",
    "cloud_cloud_fraction",
]

# Every Sentinel-5P column in the raw data starts with one of these product names
SATELLITE_PREFIXES = (
    "sulphurdioxide",
    "carbonmonoxide",
    "nitrogendioxide",
    "formaldehyde",
    "uvaerosolindex",
    "ozone",
    "uvaerosollayerheight",
    "cloud",
)


def satellite_columns(columns) -> list[str]:
    """Return the satellite measurement columns, recognised by their product prefix."""
    return [c for c in columns if c.startswith(SATELLITE_PREFIXES)]


@dataclass
class PipelineConfig:
    """Settings for run_baseline: which cities, which columns, how much data."""

    train_city: str = "Kampala"
    test_city: str = "Nairobi"
    columns: list[str] = field(default_factory=lambda: list(DEFAULT_COLUMNS))
    max_rows_per_city: int = 1200
    random_state: int = 42


def run_baseline(config: PipelineConfig | None = None) -> dict[str, float]:
    """
    Load, clean, split by city, engineer features, train and evaluate a linear baseline.

    Parameters:
    - config: pipeline settings; a default PipelineConfig() is used if omitted

    Returns:
    - dict of regression metrics (see evaluation.regression_metrics)
    """
    config = config or PipelineConfig()
    train_df, _ = data.load_datasets()
    cities = [config.train_city, config.test_city]

    scoped = data.restrict_to_scope(
        train_df, cities, config.columns, config.max_rows_per_city, config.random_state
    )
    fillable_columns = [c for c in config.columns if c not in ("city", "date")]
    cleaned = data.fill_missing_by_city(scoped, fillable_columns)
    enriched = features.add_temporal_features(cleaned)

    train_split = enriched[enriched["city"] == config.train_city]
    test_split = enriched[enriched["city"] == config.test_city]

    feature_cols = features.feature_columns(enriched)
    model = LinearRegression()
    return evaluation.evaluate_manual_split(model, train_split, test_split, feature_cols)


# ============================================================================
# Session 3 — optional modules (not needed for Session 2's practical_3)
# ============================================================================


@dataclass
class AdvancedPipelineConfig:
    """
    Settings for run_advanced. Starts with what Module 2 needs; later modules may
    add or remove fields here as your pipeline evolves — see each module's page
    under content/session3/ for what changes.
    """

    cities: list[str] = field(
        default_factory=lambda: ["Kampala", "Nairobi", "Lagos", "Bujumbura"]
    )
    # None means the identifier/target columns plus every satellite column in the data
    columns: list[str] | None = None
    # Module 7: at 0.6 the drop decision depends on which cities are in the training fold
    missing_threshold: float = 0.6
    n_features_to_select: int = 8
    # Module 5: best grid point found by tune_xgboost in the Module 5 notebook
    xgb_params: dict = field(
        default_factory=lambda: {"max_depth": 3, "learning_rate": 0.05}
    )


def run_advanced(config: AdvancedPipelineConfig | None = None) -> dict:
    """
    The Session 3 pipeline: starts where run_baseline stops, and grows one optional
    module at a time. Each module you complete under content/session3/ tells you
    exactly what to add or change here — this function is yours to write and
    maintain, not something given to you complete.

    There is deliberately no automated test for it: its correct shape depends on
    which optional modules you have added, something no fixed test could know in
    advance. Verify it by calling it from a notebook or a Python shell and
    checking that the printed metrics make sense for whatever you have built so far.

    Parameters:
    - config: pipeline settings; a default AdvancedPipelineConfig() is used if omitted

    Returns:
    - dict of metrics — the exact shape depends on which modules you have added
    """
    config = config or AdvancedPipelineConfig()
    train_df, _ = data.load_datasets()

    columns = config.columns
    if columns is None:
        # Module 4: start from all satellite columns and let RFE choose
        base_columns = [c for c in DEFAULT_COLUMNS if not c.startswith(SATELLITE_PREFIXES)]
        columns = base_columns + satellite_columns(train_df.columns)
    scoped = data.restrict_to_scope(train_df, config.cities, columns)
    # Adding month/dayofweek learns nothing from the data, so it can stay outside the Pipeline
    enriched = features.add_temporal_features(scoped)

    X = enriched.drop(columns="pm2_5")
    y = enriched["pm2_5"]
    groups = enriched["city"]

    # Module 5: XGBoost with the tuned parameters (xgboost is optional, so imported here)
    from xgboost import XGBRegressor

    # Module 7: every step that learns from data (Module 2's drop decision, Module 4's
    # RFE, the model) is fitted again inside each fold, on its training cities only
    pipeline = Pipeline(
        [
            ("cleaner", AirQualityCleaner(missing_threshold=config.missing_threshold)),
            ("rfe", RFE(LinearRegression(), n_features_to_select=config.n_features_to_select)),
            ("model", XGBRegressor(n_estimators=100, random_state=42, **config.xgb_params)),
        ]
    )

    # Module 3: hold out each city in turn; the splits are listed once so each
    # score can be matched with the city it was computed on
    splits = list(GroupKFold(n_splits=groups.nunique()).split(X, y, groups))
    scores = cross_val_score(
        pipeline, X, y, groups=groups, cv=splits, scoring="neg_root_mean_squared_error"
    )
    rmse_per_fold = -scores

    folds = [
        {"test_group": groups.iloc[test_idx[0]], "rmse": float(rmse)}
        for (_, test_idx), rmse in zip(splits, rmse_per_fold)
    ]
    return {
        "folds": folds,
        "rmse_mean": float(np.mean(rmse_per_fold)),
        "rmse_std": float(np.std(rmse_per_fold)),
    }
