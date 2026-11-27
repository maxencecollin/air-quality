# Module 9 — Model Registry

I ran `scripts/register_champion.py`. It builds the Module 7 Pipeline (`AirQualityCleaner(0.6)` → `RFE` → model) twice, evaluates each one with `cross_val_score` and `GroupKFold` (one fold per city), trains it on all the data, and registers it as a new version of `air_quality_model`:

| Version | Model (RFE estimator and final model) | Mean RMSE |
|---|---|---|
| 1 | LinearRegression | 1321.24 |
| 2 | Ridge | 29.26 |

The script promoted version 2 to the `champion` alias. In the notebook, `load_champion("air_quality_model")` returns this `Ridge` Pipeline.

## Question 1 — Which model became champion? Does it match Module 7?

`Ridge` became champion, with a mean RMSE of 29.26 against 1321.24 for `LinearRegression`.

Yes, it matches my Module 7 reflection exactly: same numbers. The `LinearRegression` Pipeline explodes on the Kampala fold (RMSE about 5190), because RFE keeps duplicated columns and the model puts huge coefficients on them. `Ridge` limits the size of the coefficients, so it stays stable on every city.

The choice is very clear here, but it is only based on the mean RMSE. A mean can hide one very bad city, so it is a good idea to also look at the per-fold scores before promoting a model. Also, the champion is only the best of these two candidates: the tuned XGBoost of `run_advanced` (27.81) was better, but it was not registered.

## Question 2 — What breaks if the code uses `models:/air_quality_model/2` instead of `@champion`?

With a fixed version, the prediction code always loads version 2. When a better model is registered as version 3, nothing changes: the code keeps using the old model, and nobody notices. To use the new model, we would have to edit the code, review it and deploy it again, only to change one number. And if we forget one place in the code, two parts of the system can use different models.

This also happens by accident: each time I run `register_champion.py`, it creates 2 new versions. The version numbers only say in which order models were registered, not which one is good.

The alias separates two questions: "which models exist" (the versions) and "which one do we use now" (`champion`). The code only knows the name and the alias. To change the model in use, we move the alias with one call, and the code does not change. It is also easy to go back: if the new champion is bad, we move the alias back to the old version. And anyone can see in the registry which version is in use, instead of searching for a number in the code.
