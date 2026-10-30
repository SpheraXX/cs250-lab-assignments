# Exercise 01 - Introduction to Machine Learning

Course: https://www.kaggle.com/learn/intro-to-machine-learning

# **How Models Work**

## **Introduction**

Decision Tree: basic building block for some of the best models in data science

![image.png](image.png)

Use data to decide how to break the houses into two groups, and then again to determine the predicted price in each group.

**fitting** or **training** the model. The data used to **fit** the model is called the **training data**.

## **Improving**

![image.png](image%201.png)

A tree that has more "splits." These are called "deeper" trees.

The point at the bottom where we make a prediction is called a **leaf.**

## **Using Pandas to Get Familiar With Your Data**

Pandas is the primary tool data scientists use for exploring and manipulating data.

The most important part of the Pandas library is the DataFrame. A DataFrame holds the type of data you might think of as a table. This is similar to a sheet in Excel, or a table in a SQL database.

```python
# save filepath to variable for easier access
melbourne_file_path = '../input/melbourne-housing-snapshot/melb_data.csv'
# read the data and store data in DataFrame titled melbourne_data
melbourne_data = pd.read_csv(melbourne_file_path) 
# print a summary of the data in Melbourne data
melbourne_data.describe()
```

![capture_temp.jpg](capture_temp.jpg)

## **Interpreting Data Description**

The first number, the **count**, shows how many rows have non-missing values.

**mean**, which is the average

**std** is the standard deviation, which measures how numerically spread out the values are.

# **Your First Machine Learning Model**

## **Selecting Data for Modeling**

**columns** property of the DataFrame

```python
melbourne_data.columns
```

![capture_temp.jpg](capture_temp%201.jpg)

```python
# dropna drops missing values (think of na as "not available")
melbourne_data = melbourne_data.dropna(axis=0)
```

## **Selecting The Prediction Target**

**dot-notation** to select the column we want to predict, which is called the **prediction target**. This single column is stored in a **Series**

```python
y = melbourne_data.Price
```

## **Choosing "Features"**

Sometimes, you will use all columns except the target as features. Other times you'll be better off with fewer features.

Select multiple features by providing a list of column names inside brackets. Each item in that list should be a string (with quotes).

```python
melbourne_features = ['Rooms', 'Bathroom', 'Landsize', 'Lattitude', 'Longtitude']
```

Define `X` and  use the `describe` method and the `head` method, which shows the top few rows.

```python
X = melbourne_data[melbourne_features]
X.describe()
X.head()
```

![capture_temp.jpg](capture_temp%202.jpg)

The image shows the `head` method

We’ll frequently find surprises in the dataset that deserve further inspection.

## **Building Your Model**

- use the **scikit-learn** library to create your models.
- you will see in the sample code.
- easily the most popular library for modeling the types of data typically stored in DataFrames.

The steps to building and using a model are:

- **Define:** What type of model will it be? A decision tree? Some other type of model? Some other parameters of the model type are specified too.
- **Fit:** Capture patterns from provided data. This is the heart of modeling.
- **Predict:** Just what it sounds like
- **Evaluate**: Determine how accurate the model's predictions are.

```python
from sklearn.tree import DecisionTreeRegressor

# Define model. Specify a number for random_state to ensure same results each run
melbourne_model = DecisionTreeRegressor(random_state=1)

# Fit model
melbourne_model.fit(X, y)
```

Output

```python
DecisionTreeRegressor(random_state=1)
```

Many machine learning models allow some randomness in model training.

Specifying a number for `random_state` ensures you get the same results in each run.

use any number, and model quality won't depend meaningfully on exactly what value you choose.

```python
print("Making predictions for the following 5 houses:")
print(X.head())
print("The predictions are")
print(melbourne_model.predict(X.head()))
```

# **Model Validation**

Many people make a huge mistake when measuring predictive accuracy. They make predictions with their *training data* and compare those predictions to the target values in the *training data*.

**Mean Absolute Error** (also called **MAE**)

The prediction error for each house is:

$$
\text{error = actual − predicted}

$$

> On average, our predictions are off by about X.
> 

Example

```python
from sklearn.metrics import mean_absolute_error

predicted_home_prices = melbourne_model.predict(X)
mean_absolute_error(y, predicted_home_prices)
```

## **The Problem with "In-Sample" Scores**

Since this pattern was derived from the training data, the model will appear accurate in the training data.

But if this pattern doesn't hold when the model sees new data, the model would be very inaccurate when used in practice.

## **Coding It**

The scikit-learn library has a function `train_test_split` to break up the data into two pieces. 

- We'll use some of that data as training data to fit the model
- We'll use the other data as validation data to calculate `mean_absolute_error`.

```python
from sklearn.model_selection import train_test_split

# split data into training and validation data, for both features and target
# The split is based on a random number generator. Supplying a numeric value to
# the random_state argument guarantees we get the same split every time we
# run this script.
train_X, val_X, train_y, val_y = train_test_split(X, y, random_state = 0)
# Define model
melbourne_model = DecisionTreeRegressor()
# Fit model
melbourne_model.fit(train_X, train_y)

# get predicted prices on validation data
val_predictions = melbourne_model.predict(val_X)
print(mean_absolute_error(val_y, val_predictions))
```

# **Underfitting and Overfitting**

## **Experimenting With Different Models**

scikit-learn's [documentation](http://scikit-learn.org/stable/modules/generated/sklearn.tree.DecisionTreeRegressor.html) that the decision tree model has many options (more than you'll want or need for a long time). 

The most important options determine the tree's depth.

As the tree gets deeper, the dataset gets sliced up into leaves with fewer houses.

Leaves with very few houses will make predictions that are quite close to those homes' actual values, but they may make very unreliable predictions for new data (because each prediction is based on only a few houses).

This is a phenomenon called **overfitting**, where a model matches the training data almost perfectly,

When a model fails to capture important distinctions and patterns in the data, so it performs poorly even in training data, that is called **underfitting**.

![image.png](image%202.png)

the *max_leaf_nodes* argument provides a very sensible way to control overfitting vs underfitting. The more leaves we allow the model to make, the more we move from the underfitting area in the above graph to the overfitting area.

```python
from sklearn.metrics import mean_absolute_error
from sklearn.tree import DecisionTreeRegressor

def get_mae(max_leaf_nodes, train_X, val_X, train_y, val_y):
    model = DecisionTreeRegressor(max_leaf_nodes=max_leaf_nodes, random_state=0)
    model.fit(train_X, train_y)
    preds_val = model.predict(val_X)
    mae = mean_absolute_error(val_y, preds_val)
    return(mae)
    
# compare MAE with differing values of max_leaf_nodes
for max_leaf_nodes in [5, 50, 500, 5000]:
    my_mae = get_mae(max_leaf_nodes, train_X, val_X, train_y, val_y)
    print("Max leaf nodes: %d  \t\t Mean Absolute Error:  %d" %(max_leaf_nodes, my_mae))
```

## Conclusion

Here's the takeaway: Models can suffer from either:

- **Overfitting:** capturing spurious patterns that won't recur in the future, leading to less accurate predictions, or
- **Underfitting:** failing to capture relevant patterns, again leading to less accurate predictions.

**validation** data measures a candidate model's accuracy

# **Random Forests**

## **Introduction**

A deep tree with lots of leaves will overfit because each prediction is coming from historical data from only the few houses at its leaf. But a shallow tree with few leaves will perform poorly because it fails to capture as many distinctions in the raw data.

The **random forest** uses many trees, and it makes a prediction by averaging the predictions of each component tree.

It generally has much better predictive accuracy than a single decision tree and it works well with default parameters.

## **Example**

Use the `RandomForestRegressor` class instead of `DecisionTreeRegressor`.

```python
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error

forest_model = RandomForestRegressor(random_state=1)
forest_model.fit(train_X, train_y)
melb_preds = forest_model.predict(val_X)
print(mean_absolute_error(val_y, melb_preds))
```

Output

```python
191669.7536453626
```

## Conclusion

This is a big improvement over the best decision tree error of 250,000.

One of the best features of Random Forest models is that they generally work reasonably even without this tuning.

# **Machine Learning Competitions**

Machine learning competitions are a great way to improve your data science skills and measure your progress.

Create and submit predictions for the **House Prices Competition for Kaggle Learn Users**.

# **Personal Conclusion**

- A machine learning model learns patterns from the **training data**, then uses these patterns to predict new data. The decision tree is the easiest model to start with.
- Before building a model, I should look at the data first with `describe()` and `head()`. The data often has missing values, so I need to clean it (for example with `dropna`).
- Building a model always has 4 steps: **Define**, **Fit**, **Predict**, **Evaluate**. scikit-learn makes these steps very short and simple.
- The biggest lesson for me: I must not check the model on the same data I used to train it. I need to split the data with `train_test_split` and use **validation data** to calculate the **MAE**.
- A tree that is too deep leads to **overfitting**, and a tree that is too shallow leads to **underfitting**. I can try different values of `max_leaf_nodes` and choose the one with the lowest MAE.
- A **random forest** averages many trees, so its error is lower than a single decision tree, even with default parameters. In the future, I will try a random forest first when I need a quick and good model.
