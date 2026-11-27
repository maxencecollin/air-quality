"""Register two versions of Module 7's pipeline and promote the better one to champion."""

from sklearn.feature_selection import RFE
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.model_selection import GroupKFold, cross_val_score
from sklearn.pipeline import Pipeline

from air_quality import data, features, registry
from air_quality.transformers import AirQualityCleaner

ALL_CITIES = ["Kampala", "Nairobi", "Lagos", "Bujumbura"]
EXCLUDED_RAW_COLUMNS = {"id", "site_id", "country", "month"}
MODEL_NAME = "air_quality_model"


def main() -> None:
    """
    Rebuild Module 7's chained Pipeline (AirQualityCleaner + RFE + a model)
    twice, once with LinearRegression and once with Ridge, register each as
    a new version of MODEL_NAME, and promote whichever one scores better on
    cross_val_score to the "champion" alias.
    """
    # TODO: reuse the Module 2/4 functions you already completed —
    # restrict_to_scope (scope to ALL_CITIES and every column except
    # EXCLUDED_RAW_COLUMNS) and add_temporal_features — to rebuild enriched
    # on the wide scope. For each of LinearRegression and Ridge: build
    # Pipeline([("cleaner", AirQualityCleaner(missing_threshold=0.6)),
    # ("selector", RFE(estimator=<a fresh instance>, n_features_to_select=8)),
    # ("model", <a fresh instance>)]) — two separate instances of the same
    # class, not one shared object. Evaluate it with cross_val_score(...,
    # groups=enriched["city"], cv=GroupKFold(n_splits=4),
    # scoring="neg_root_mean_squared_error") to get a comparable rmse_mean,
    # then fit the pipeline on the *entire* enriched dataset
    # (pipeline.fit(enriched, enriched["pm2_5"])) before registering it with
    # registry.register_pipeline(pipeline, MODEL_NAME) — cross_val_score
    # only estimates performance, the registered version should be trained
    # on everything you trust that estimate to generalize from. Keep each
    # version's rmse_mean, then call
    # registry.promote_to_champion(MODEL_NAME, <the better version>) for
    # whichever one scored lower, and print a short summary of both
    # candidates and which one won.
    train_df, _ = data.load_datasets()
    columns = [c for c in train_df.columns if c not in EXCLUDED_RAW_COLUMNS]
    scoped = data.restrict_to_scope(train_df, ALL_CITIES, columns)
    enriched = features.add_temporal_features(scoped)

    candidates = {"LinearRegression": LinearRegression, "Ridge": Ridge}
    results = {}
    for name, model_class in candidates.items():
        # Two separate instances: RFE and the final model must not share one object
        pipeline = Pipeline(
            [
                ("cleaner", AirQualityCleaner(missing_threshold=0.6)),
                ("selector", RFE(estimator=model_class(), n_features_to_select=8)),
                ("model", model_class()),
            ]
        )
        scores = cross_val_score(
            pipeline,
            enriched,
            enriched["pm2_5"],
            groups=enriched["city"],
            cv=GroupKFold(n_splits=4),
            scoring="neg_root_mean_squared_error",
        )
        rmse_mean = float(-scores.mean())

        # cross_val_score only estimates performance: the registered version is
        # trained on the whole dataset
        pipeline.fit(enriched, enriched["pm2_5"])
        version = registry.register_pipeline(pipeline, MODEL_NAME)
        results[name] = {"version": version, "rmse_mean": rmse_mean}
        print(f"{name}: version {version}, rmse_mean {rmse_mean:.2f}")

    winner = min(results, key=lambda name: results[name]["rmse_mean"])
    registry.promote_to_champion(MODEL_NAME, results[winner]["version"])
    print(f"Champion: {winner} (version {results[winner]['version']})")


if __name__ == "__main__":
    main()
