# Module 7 — A Scikit-learn Transformer

`run_advanced` is now one `Pipeline`: `AirQualityCleaner(missing_threshold=0.6)` → `RFE(LinearRegression(), 8)` → the tuned `XGBRegressor` from Module 5. It is evaluated with `cross_val_score` and `GroupKFold` (one fold per city), so the drop decision, the feature selection and the model are all learned again in each fold, only on the training cities.

| Setup | Kampala | Nairobi | Lagos | Bujumbura | Mean RMSE |
|---|---|---|---|---|---|
| Module 5 (cleaning and RFE done before the split) | 13.7 | 24.9 | 51.8 | 19.8 | 27.57 |
| Module 7 `run_advanced` (everything inside the Pipeline) | 14.5 | 25.1 | 53.3 | 18.4 | 27.81 |

(RMSE per held-out city, in µg/m³.)

The score is a little worse, but it is more honest: the held-out city no longer helps choose the columns.

The threshold matters here. With all 4 cities, `AirQualityCleaner(0.6)` drops 28 columns. When Kampala or Nairobi is held out, it drops only 19. So before this module, the held-out city really changed which columns were used.

## Question 1 — If `fit` took its means from a global variable or a file, would `clone()` still prevent leakage?

No. `clone()` only creates a new, empty copy of the transformer with the same parameters (from `get_params()`). It removes what was learned (`means_`), but it does not control what `fit` reads.

`cross_val_score` protects us because it gives `fit` only the training rows of the fold. If `fit` ignores its `X` and reads the means from a global variable or a file built on the whole dataset, the held-out city is inside those means, and every fold uses them. The leak is back, and nothing shows it: no error, just a score that is too good.

So the guarantee comes from a contract: `fit` must learn only from the `X` it receives. `clone()` and `Pipeline` only work if we respect it.

## Question 2 — Why are Module 2's threshold and Module 4's RFE the same problem as a bad `fit`?

Both of them learn a decision from data. The threshold decides which columns to drop, RFE decides which columns to keep. This is exactly what a `fit` does.

In Modules 2 to 5, I made these decisions once on the 4 cities, before `GroupKFold`. So for each fold, the decision had already seen the held-out city. This is the same as a `fit` that reads data it should not see: the model is evaluated on a city that helped prepare its own inputs. The only difference is that the decision was hidden in a function call before the evaluation, so it was easy to miss.

Putting both steps inside the `Pipeline` fixes them the same way: each fold learns its own decision from its training cities only.

## Question 3 — Is one fold an outlier, and why?

In `run_advanced`, Lagos is the outlier: RMSE 53.3, while the other cities are between 14 and 25. When Lagos is held out, the model is trained on Kampala, Nairobi and Bujumbura. Their mean PM2.5 is 23, 19 and 31, while Lagos has 46. The model has almost never seen such polluted days, so it cannot predict them. This was already the case in Module 3.

But I found a much bigger outlier when I tried the setup of Module 4 (`LinearRegression` as RFE estimator and as model) inside the Pipeline:

| Setup (threshold 0.6) | Kampala | Nairobi | Lagos | Bujumbura | Mean RMSE |
|---|---|---|---|---|---|
| LinearRegression + LinearRegression | **5189.8** | 25.7 | 51.5 | 17.9 | 1321.24 |
| Ridge + Ridge | 15.6 | 26.0 | 55.1 | 20.4 | 29.26 |
| LinearRegression + XGBoost (`run_advanced`) | 14.5 | 25.1 | 53.3 | 18.4 | 27.81 |

When Kampala is held out, the linear model explodes: its predictions on Kampala go from −78,221 to 1,640 µg/m³. The training cities are Nairobi, Lagos and Bujumbura, only about 2,500 rows (Kampala alone has 5,596 of the 8,071 rows). On this smaller data, the cleaner keeps more columns (only 19 dropped instead of 28), and RFE picks a different set: two `sensor_azimuth_angle` columns that are 100 % correlated, and two SO2 columns correlated at 0.97. This is the multicollinearity problem of Module 4 again: the largest coefficient is about 41,900.

In Module 4, the same model gave 27.63, because RFE was done on all 4 cities, Kampala included. The leak was hiding this problem. Without the leak, we see that the linear model is not stable when Kampala, the biggest city, is not in the training data.

## Question 4 — What changes with `Ridge`?

With `Ridge` as RFE estimator and final model, the Kampala fold goes from 5189.8 to 15.6, and the mean RMSE from 1321 to 29.26. The largest coefficient goes from about 41,900 to 129, and the predictions on Kampala stay between −11 and 45.

`Ridge` adds a penalty on large coefficients. When two columns say the same thing, `LinearRegression` can give one a huge positive coefficient and the other a huge negative one: on the training data they cancel out, but on a new city they do not, and the predictions explode. `Ridge` does not allow such big coefficients, so it shares the effect between the duplicated columns. It is a bit less exact on the training data, but much more stable on a new city. It also changes the columns RFE keeps, because RFE ranks the columns by the size of their coefficients.

On the other folds, `Ridge` is close to `LinearRegression`, or a little worse (Lagos 55.1). And it is still a bit worse than `run_advanced` with XGBoost (27.81). Trees do not use coefficients, so XGBoost does not have this problem.

One limit: I used `Ridge` with its default penalty (`alpha=1.0`) and without scaling the columns. The satellite columns have very different scales, so the penalty does not act the same way on each column. Adding a `StandardScaler` in the Pipeline and tuning `alpha` would be the next step.
