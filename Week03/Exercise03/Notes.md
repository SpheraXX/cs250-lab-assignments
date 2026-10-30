# Exercise 03 - Intermediate Machine Learning

Course: https://www.kaggle.com/learn/intermediate-machine-learning

# **Introduction**

In this course, you will accelerate your machine learning expertise by learning how to:

- tackle data types often found in real-world datasets (**missing values**, **categorical variables**),
- design **pipelines** to improve the quality of your machine learning code,
- use advanced techniques for model validation (**cross-validation**),
- build state-of-the-art models that are widely used to win Kaggle competitions (**XGBoost**), and
- avoid common and important data science mistakes (**leakage**).

The hands-on exercises use data from the **Housing Prices Competition for Kaggle Learn Users**, where you'll use 79 different explanatory variables to predict home prices.

# **Missing Values**

## **Introduction**

Most machine learning libraries (including scikit-learn) give an error if you try to build a model using data with missing values.

## **Three Approaches**

### 1) A Simple Option: Drop Columns with Missing Values

![drop columns](images/Sax80za.png)

Unless most values in the dropped columns are missing, the model loses access to a lot of (potentially useful!) information with this approach.

### 2) A Better Option: Imputation

**Imputation** fills in the missing values with some number. For instance, we can fill in the mean value along each column.

![imputation](images/4BpnlPA.png)

The imputed value won't be exactly right in most cases, but it usually leads to more accurate models than you would get from dropping the column entirely.

### 3) An Extension To Imputation

We impute the missing values, as before. And, additionally, for each column with missing entries in the original dataset, we add a new column that shows the location of the imputed entries.

![extension to imputation](images/UWOyg4a.png)

In some cases, this will meaningfully improve results. In other cases, it doesn't help at all.

## **Example**

```python
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error

# Function for comparing different approaches
def score_dataset(X_train, X_valid, y_train, y_valid):
    model = RandomForestRegressor(n_estimators=10, random_state=0)
    model.fit(X_train, y_train)
    preds = model.predict(X_valid)
    return mean_absolute_error(y_valid, preds)
```

Approach 1 (Drop Columns with Missing Values)

```python
cols_with_missing = [col for col in X_train.columns
                     if X_train[col].isnull().any()]

reduced_X_train = X_train.drop(cols_with_missing, axis=1)
reduced_X_valid = X_valid.drop(cols_with_missing, axis=1)
```

Approach 2 (Imputation): use `SimpleImputer` to replace missing values with the mean value along each column.

```python
from sklearn.impute import SimpleImputer

my_imputer = SimpleImputer()
imputed_X_train = pd.DataFrame(my_imputer.fit_transform(X_train))
imputed_X_valid = pd.DataFrame(my_imputer.transform(X_valid))

# Imputation removed column names; put them back
imputed_X_train.columns = X_train.columns
imputed_X_valid.columns = X_valid.columns
```

Approach 3 (An Extension to Imputation)

```python
for col in cols_with_missing:
    X_train_plus[col + '_was_missing'] = X_train_plus[col].isnull()
    X_valid_plus[col + '_was_missing'] = X_valid_plus[col].isnull()
```

| Approach | MAE |
| :--- | :--- |
| 1. Drop columns | 183550 |
| 2. Imputation | 178166 |
| 3. Extension to imputation | 178927 |

For each column, less than half of the entries are missing. Thus, dropping the columns removes a lot of useful information, and so it makes sense that imputation would perform better.

## Conclusion

As is common, imputing missing values (in Approach 2 and Approach 3) yielded better results, relative to when we simply dropped columns with missing values (in Approach 1).

# **Categorical Variables**

## **Introduction**

A **categorical variable** takes only a limited number of values.

You will get an error if you try to plug these variables into most machine learning models in Python without preprocessing them first.

## **Three Approaches**

### 1) Drop Categorical Variables

This approach will only work well if the columns did not contain useful information.

### 2) Ordinal Encoding

**Ordinal encoding** assigns each unique value to a different integer.

![ordinal encoding](images/tEogUAr.png)

This approach assumes an ordering of the categories: "Never" (0) < "Rarely" (1) < "Most days" (2) < "Every day" (3).

For tree-based models (like decision trees and random forests), you can expect ordinal encoding to work well with **ordinal variables**.

### 3) One-Hot Encoding

**One-hot encoding** creates new columns indicating the presence (or absence) of each possible value in the original data.

![one-hot encoding](images/TW5m0aJ.png)

In contrast to ordinal encoding, one-hot encoding does not assume an ordering of the categories. We refer to categorical variables without an intrinsic ranking as **nominal variables**.

One-hot encoding generally does not perform well if the categorical variable takes on a large number of values (i.e., you generally won't use it for variables taking more than 15 different values).

## **Example**

The `object` dtype indicates a column has text.

```python
# Get list of categorical variables
s = (X_train.dtypes == 'object')
object_cols = list(s[s].index)
```

Approach 1 (Drop Categorical Variables)

```python
drop_X_train = X_train.select_dtypes(exclude=['object'])
drop_X_valid = X_valid.select_dtypes(exclude=['object'])
```

Approach 2 (Ordinal Encoding)

```python
from sklearn.preprocessing import OrdinalEncoder

label_X_train = X_train.copy()
label_X_valid = X_valid.copy()

ordinal_encoder = OrdinalEncoder()
label_X_train[object_cols] = ordinal_encoder.fit_transform(X_train[object_cols])
label_X_valid[object_cols] = ordinal_encoder.transform(X_valid[object_cols])
```

Approach 3 (One-Hot Encoding)

- We set `handle_unknown='ignore'` to avoid errors when the validation data contains classes that aren't represented in the training data, and
- setting `sparse=False` ensures that the encoded columns are returned as a numpy array (instead of a sparse matrix).

```python
from sklearn.preprocessing import OneHotEncoder

OH_encoder = OneHotEncoder(handle_unknown='ignore', sparse=False)
OH_cols_train = pd.DataFrame(OH_encoder.fit_transform(X_train[object_cols]))
OH_cols_valid = pd.DataFrame(OH_encoder.transform(X_valid[object_cols]))

# One-hot encoding removed index; put it back
OH_cols_train.index = X_train.index
OH_cols_valid.index = X_valid.index

# Remove categorical columns (will replace with one-hot encoding)
num_X_train = X_train.drop(object_cols, axis=1)
num_X_valid = X_valid.drop(object_cols, axis=1)

# Add one-hot encoded columns to numerical features
OH_X_train = pd.concat([num_X_train, OH_cols_train], axis=1)
OH_X_valid = pd.concat([num_X_valid, OH_cols_valid], axis=1)
```

| Approach | MAE |
| :--- | :--- |
| 1. Drop categorical variables | 175703 |
| 2. Ordinal encoding | 165936 |
| 3. One-hot encoding | 166089 |

## **Which approach is best?**

In general, one-hot encoding (Approach 3) will typically perform best, and dropping the categorical columns (Approach 1) typically performs worst, but it varies on a case-by-case basis.

# **Pipelines**

## **Introduction**

**Pipelines** are a simple way to keep your data preprocessing and modeling code organized. Specifically, a pipeline bundles preprocessing and modeling steps so you can use the whole bundle as if it were a single step.

Benefits:

- **Cleaner Code:** you won't need to manually keep track of your training and validation data at each step.
- **Fewer Bugs:** There are fewer opportunities to misapply a step or forget a preprocessing step.
- **Easier to Productionize**
- **More Options for Model Validation**

## **Example**

### Step 1: Define Preprocessing Steps

We use the `ColumnTransformer` class to bundle together different preprocessing steps.

```python
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import OneHotEncoder

# Preprocessing for numerical data
numerical_transformer = SimpleImputer(strategy='constant')

# Preprocessing for categorical data
categorical_transformer = Pipeline(steps=[
    ('imputer', SimpleImputer(strategy='most_frequent')),
    ('onehot', OneHotEncoder(handle_unknown='ignore'))
])

# Bundle preprocessing for numerical and categorical data
preprocessor = ColumnTransformer(
    transformers=[
        ('num', numerical_transformer, numerical_cols),
        ('cat', categorical_transformer, categorical_cols)
    ])
```

### Step 2: Define the Model

```python
from sklearn.ensemble import RandomForestRegressor

model = RandomForestRegressor(n_estimators=100, random_state=0)
```

### Step 3: Create and Evaluate the Pipeline

- With the pipeline, we preprocess the training data and fit the model in a single line of code.
- With the pipeline, we supply the unprocessed features in `X_valid` to the `predict()` command, and the pipeline automatically preprocesses the features before generating predictions.

```python
from sklearn.metrics import mean_absolute_error

my_pipeline = Pipeline(steps=[('preprocessor', preprocessor),
                              ('model', model)
                             ])

my_pipeline.fit(X_train, y_train)
preds = my_pipeline.predict(X_valid)

score = mean_absolute_error(y_valid, preds)
print('MAE:', score)
```

Output

```text
MAE: 160679.18917034855
```

## Conclusion

Pipelines are valuable for cleaning up machine learning code and avoiding errors, and are especially useful for workflows with sophisticated data preprocessing.

# **Cross-Validation**

## **Introduction**

Machine learning is an iterative process.

In general, the larger the validation set, the less randomness (aka "noise") there is in our measure of model quality, and the more reliable it will be. Unfortunately, we can only get a large validation set by removing rows from our training data, and smaller training datasets mean worse models!

## **What is cross-validation?**

In **cross-validation**, we run our modeling process on different subsets of the data to get multiple measures of model quality.

We could begin by dividing the data into 5 pieces, each 20% of the full dataset. In this case, we say that we have broken the data into 5 "**folds**".

![cross-validation](images/9k60cVA.png)

We repeat this process, using every fold once as the holdout set. Putting this together, 100% of the data is used as holdout at some point.

## **When should you use cross-validation?**

Cross-validation gives a more accurate measure of model quality. However, it can take longer to run, because it estimates multiple models (one for each fold).

- For small datasets, where extra computational burden isn't a big deal, you should run cross-validation.
- For larger datasets, a single validation set is sufficient.

## **Example**

While it's possible to do cross-validation without pipelines, it is quite difficult!

```python
from sklearn.ensemble import RandomForestRegressor
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer

my_pipeline = Pipeline(steps=[('preprocessor', SimpleImputer()),
                              ('model', RandomForestRegressor(n_estimators=50,
                                                              random_state=0))
                             ])
```

We obtain the cross-validation scores with the `cross_val_score()` function from scikit-learn. We set the number of folds with the `cv` parameter.

```python
from sklearn.model_selection import cross_val_score

# Multiply by -1 since sklearn calculates *negative* MAE
scores = -1 * cross_val_score(my_pipeline, X, y,
                              cv=5,
                              scoring='neg_mean_absolute_error')

print("MAE scores:\n", scores)
print("Average MAE score (across experiments):")
print(scores.mean())
```

Output

```text
MAE scores:
 [301628.7893587  303164.4782723  287298.331666   236061.84754543
 260383.45111427]
Average MAE score (across experiments):
277707.3795913405
```

Scikit-learn has a convention where all metrics are defined so a high number is better.

## Conclusion

Using cross-validation yields a much better measure of model quality, with the added benefit of cleaning up our code: note that we no longer need to keep track of separate training and validation sets.

# **XGBoost**

## **Introduction**

We refer to the random forest method as an "**ensemble method**". By definition, ensemble methods combine the predictions of several models.

## **Gradient Boosting**

**Gradient boosting** is a method that goes through cycles to iteratively add models into an ensemble.

- First, we use the current ensemble to generate predictions for each observation in the dataset.
- These predictions are used to calculate a loss function (like mean squared error, for instance).
- Then, we use the loss function to fit a new model that will be added to the ensemble.
- Finally, we add the new model to ensemble, and ...
- ... repeat!

![gradient boosting](images/MvCGENh.png)

## **Example**

**XGBoost** stands for extreme gradient boosting, which is an implementation of gradient boosting with several additional features focused on performance and speed.

```python
from xgboost import XGBRegressor
from sklearn.metrics import mean_absolute_error

my_model = XGBRegressor()
my_model.fit(X_train, y_train)

predictions = my_model.predict(X_valid)
print("Mean Absolute Error: " + str(mean_absolute_error(predictions, y_valid)))
```

## **Parameter Tuning**

### `n_estimators`

`n_estimators` specifies how many times to go through the modeling cycle described above. It is equal to the number of models that we include in the ensemble.

- Too low a value causes underfitting.
- Too high a value causes overfitting.

Typical values range from 100-1000.

### `early_stopping_rounds`

Early stopping causes the model to stop iterating when the validation score stops improving. It's smart to set a high value for `n_estimators` and then use `early_stopping_rounds` to find the optimal time to stop iterating.

Setting `early_stopping_rounds=5` is a reasonable choice. You also need to set aside some data for calculating the validation scores - this is done by setting the `eval_set` parameter.

```python
my_model = XGBRegressor(n_estimators=500)
my_model.fit(X_train, y_train,
             early_stopping_rounds=5,
             eval_set=[(X_valid, y_valid)],
             verbose=False)
```

### `learning_rate`

We can multiply the predictions from each model by a small number (known as the **learning rate**) before adding them in.

In general, a small learning rate and large number of estimators will yield more accurate XGBoost models. As default, XGBoost sets `learning_rate=0.1`.

### `n_jobs`

It's common to set the parameter `n_jobs` equal to the number of cores on your machine. On smaller datasets, this won't help.

```python
my_model = XGBRegressor(n_estimators=1000, learning_rate=0.05, n_jobs=4)
my_model.fit(X_train, y_train,
             early_stopping_rounds=5,
             eval_set=[(X_valid, y_valid)],
             verbose=False)
```

## Conclusion

XGBoost is a leading software library for working with standard tabular data. With careful parameter tuning, you can train highly accurate models.

# **Data Leakage**

## **Introduction**

**Data leakage** (or leakage) happens when your training data contains information about the target, but similar data will not be available when the model is used for prediction.

Leakage causes a model to look accurate until you start making decisions with the model, and then the model becomes very inaccurate.

There are two main types of leakage: **target leakage** and **train-test contamination**.

### Target leakage

Target leakage occurs when your predictors include data that will not be available at the time you make predictions.

Example: people take antibiotic medicines after getting pneumonia in order to recover. `took_antibiotic_medicine` is frequently changed after the value for `got_pneumonia` is determined. This is target leakage.

To prevent this type of data leakage, any variable updated (or created) after the target value is realized should be excluded.

![target leakage](images/y7hfTYe.png)

### Train-Test Contamination

Validation is meant to be a measure of how the model does on data that it hasn't considered before. You can corrupt this process in subtle ways if the validation data affects the preprocessing behavior.

If your validation is based on a simple train-test split, exclude the validation data from any type of fitting, including the fitting of preprocessing steps. This is easier if you use scikit-learn pipelines.

## **Example**

Credit card applications dataset:

```python
from sklearn.pipeline import make_pipeline
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import cross_val_score

my_pipeline = make_pipeline(RandomForestClassifier(n_estimators=100))
cv_scores = cross_val_score(my_pipeline, X, y,
                            cv=5,
                            scoring='accuracy')

print("Cross-validation accuracy: %f" % cv_scores.mean())
```

Output

```text
Cross-validation accuracy: 0.981052
```

It's very rare to find models that are accurate 98% of the time. It happens, but it's uncommon enough that we should inspect the data more closely for target leakage.

Everyone who did not receive a card had no expenditures, while only 2% of those who received a card had no expenditures. This seems to be a case of target leakage.

```python
# Drop leaky predictors from dataset
potential_leaks = ['expenditure', 'share', 'active', 'majorcards']
X2 = X.drop(potential_leaks, axis=1)

cv_scores = cross_val_score(my_pipeline, X2, y,
                            cv=5,
                            scoring='accuracy')

print("Cross-val accuracy: %f" % cv_scores.mean())
```

Output

```text
Cross-val accuracy: 0.830919
```

This accuracy is quite a bit lower. However, we can expect it to be right about 80% of the time when used on new applications.

## Conclusion

Data leakage can be multi-million dollar mistake in many data science applications. Careful separation of training and validation data can prevent train-test contamination, and pipelines can help implement this separation. Likewise, a combination of caution, common sense, and data exploration can help identify target leakage.

# **Personal Conclusion**

- Real data is not clean. It often has **missing values** and **categorical variables**, and most models cannot use them directly.
- For missing values, **imputation** is usually better than dropping the whole column, because dropping loses a lot of useful information.
- For categorical variables, **ordinal encoding** is good when the values have an order, and **one-hot encoding** is good when they have no order. But one-hot encoding is not good when a column has too many different values.
- A **pipeline** puts preprocessing and the model together, so my code is shorter and I make fewer mistakes. I think I will use it in every project from now on.
- **Cross-validation** gives a more reliable score than one validation set, but it runs slower. It is a good choice for small datasets.
- **XGBoost** builds many models one by one, and each new model fixes the errors of the old ones. I need to tune `n_estimators`, `early_stopping_rounds` and `learning_rate` to get a good result.
- The most important lesson for me is **data leakage**. A very high score (like 98%) is not always good news; it can be a sign of leakage. I must check that every feature is available at the time of prediction, and I must not fit preprocessing on the validation data.
