# Exercise 02 - Pandas

Course: https://www.kaggle.com/learn/pandas

# **Creating, Reading and Writing**

## **Getting started**

```python
import pandas as pd
```

## **Creating data**

There are two core objects in pandas: the **DataFrame** and the **Series**.

### DataFrame

A DataFrame is a table. It contains an array of individual entries, each of which has a certain value. Each entry corresponds to a row (or record) and a column.

```python
pd.DataFrame({'Yes': [50, 21], 'No': [131, 2]})
```

![output](images/creating-reading-and-writing_1.png)

Output

```text
   Yes   No
0   50  131
1   21    2
```

The syntax for declaring a new one is a dictionary whose keys are the column names, and whose values are a list of entries.

The list of row labels used in a DataFrame is known as an **Index**. We can assign values to it by using an `index` parameter in our constructor:

```python
pd.DataFrame({'Bob': ['I liked it.', 'It was awful.'],
              'Sue': ['Pretty good.', 'Bland.']},
             index=['Product A', 'Product B'])
```

![output](images/creating-reading-and-writing_3.png)

### Series

A Series, by contrast, is a sequence of data values. If a DataFrame is a table, a Series is a list.

```python
pd.Series([1, 2, 3, 4, 5])
```

![output](images/creating-reading-and-writing_4.png)

A Series does not have a column name, it only has one overall `name`:

```python
pd.Series([30, 35, 40], index=['2015 Sales', '2016 Sales', '2017 Sales'], name='Product A')
```

![output](images/creating-reading-and-writing_5.png)

It's helpful to think of a DataFrame as actually being just a bunch of Series "glued together".

## **Reading data files**

A CSV file is a table of values separated by commas. Hence the name: "Comma-Separated Values", or CSV.

```python
wine_reviews = pd.read_csv("../input/wine-reviews/winemag-data-130k-v2.csv")
wine_reviews.shape
```

Output

```text
(129971, 14)
```

The `head()` command grabs the first five rows.

To make pandas use that column for the index (instead of creating a new one from scratch), we can specify an `index_col`.

```python
wine_reviews = pd.read_csv("../input/wine-reviews/winemag-data-130k-v2.csv", index_col=0)
wine_reviews.head()
```

![output](images/creating-reading-and-writing_7.png)

# **Indexing, Selecting & Assigning**

## **Native accessors**

Columns in a pandas DataFrame work in much the same way (as an attribute of an object).

```python
reviews.country
reviews['country']
```

![output](images/indexing-selecting-assigning_2.png)

![output](images/indexing-selecting-assigning_3.png)

The indexing operator `[]` does have the advantage that it can handle column names with reserved characters in them.

To drill down to a single specific value, we need only use the indexing operator `[]` once more:

```python
reviews['country'][0]
```

## **Indexing in pandas**

Pandas has its own accessor operators, `loc` and `iloc`. For more advanced operations, these are the ones you're supposed to be using.

### Index-based selection

**index-based selection**: selecting data based on its numerical position in the data. `iloc` follows this paradigm.

```python
reviews.iloc[0]
```

![output](images/indexing-selecting-assigning_4.png)

Both `loc` and `iloc` are row-first, column-second. This is the opposite of what we do in native Python, which is column-first, row-second.

```python
reviews.iloc[:, 0]        # a column
reviews.iloc[:3, 0]       # first 3 rows of the column
reviews.iloc[1:3, 0]
reviews.iloc[[0, 1, 2], 0]
reviews.iloc[-5:]         # last five elements
```

![output](images/indexing-selecting-assigning_5.png)

![output](images/indexing-selecting-assigning_6.png)

![output](images/indexing-selecting-assigning_7.png)

![output](images/indexing-selecting-assigning_8.png)

![output](images/indexing-selecting-assigning_9.png)

### Label-based selection

**label-based selection**: it's the data index value, not its position, which matters. `loc` follows this paradigm.

```python
reviews.loc[0, 'country']
reviews.loc[:, ['taster_name', 'taster_twitter_handle', 'points']]
```

![output](images/indexing-selecting-assigning_10.png)

### Choosing between `loc` and `iloc`

`iloc` uses the Python stdlib indexing scheme, where the first element of the range is included and the last one excluded. So `0:10` will select entries `0,...,9`. `loc`, meanwhile, indexes inclusively. So `0:10` will select entries `0,...,10`.

## **Manipulating the index**

The `set_index()` method can be used to do the job.

```python
reviews.set_index("title")
```

![output](images/indexing-selecting-assigning_11.png)

## **Conditional selection**

```python
reviews.country == 'Italy'
```

![output](images/indexing-selecting-assigning_12.png)

This operation produced a Series of True/False booleans based on the country of each record. This result can then be used inside of `loc` to select the relevant data:

```python
reviews.loc[reviews.country == 'Italy']
reviews.loc[(reviews.country == 'Italy') & (reviews.points >= 90)]   # and
reviews.loc[(reviews.country == 'Italy') | (reviews.points >= 90)]   # or
```

![output](images/indexing-selecting-assigning_13.png)

![output](images/indexing-selecting-assigning_14.png)

![output](images/indexing-selecting-assigning_15.png)

Built-in conditional selectors:

- `isin` lets you select data whose value "is in" a list of values.
- `isnull` (and its companion `notnull`) let you highlight values which are (or are not) empty (NaN).

```python
reviews.loc[reviews.country.isin(['Italy', 'France'])]
reviews.loc[reviews.price.notnull()]
```

![output](images/indexing-selecting-assigning_16.png)

![output](images/indexing-selecting-assigning_17.png)

## **Assigning data**

You can assign either a constant value or an iterable of values:

```python
reviews['critic'] = 'everyone'
reviews['index_backwards'] = range(len(reviews), 0, -1)
```

# **Summary Functions and Maps**

## **Summary functions**

The `describe()` method generates a high-level summary of the attributes of the given column. It is type-aware, meaning that its output changes based on the data type of the input.

```python
reviews.points.describe()
reviews.taster_name.describe()
```

![output](images/summary-functions-and-maps_2.png)

![output](images/summary-functions-and-maps_3.png)

```python
reviews.points.mean()                 # mean
reviews.taster_name.unique()          # list of unique values
reviews.taster_name.value_counts()    # unique values and how often they occur
```

![output](images/summary-functions-and-maps_4.png)

![output](images/summary-functions-and-maps_5.png)

## **Maps**

A **map** is a term, borrowed from mathematics, for a function that takes one set of values and "maps" them to another set of values.

`map()` is the first, and slightly simpler one.

```python
review_points_mean = reviews.points.mean()
reviews.points.map(lambda p: p - review_points_mean)
```

![output](images/summary-functions-and-maps_6.png)

The function you pass to `map()` should expect a single value from the Series, and return a transformed version of that value.

`apply()` is the equivalent method if we want to transform a whole DataFrame by calling a custom method on each row.

```python
def remean_points(row):
    row.points = row.points - review_points_mean
    return row

reviews.apply(remean_points, axis='columns')
```

![output](images/summary-functions-and-maps_7.png)

Note that `map()` and `apply()` return new, transformed Series and DataFrames, respectively. They don't modify the original data they're called on.

Pandas provides many common mapping operations as built-ins:

```python
reviews.points - review_points_mean
reviews.country + " - " + reviews.region_1
```

![output](images/summary-functions-and-maps_9.png)

![output](images/summary-functions-and-maps_10.png)

These operators are faster than `map()` or `apply()` because they use speed ups built into pandas. However, they are not as flexible as `map()` or `apply()`, which can do more advanced things, like applying conditional logic.

# **Grouping and Sorting**

## **Groupwise analysis**

```python
reviews.groupby('points').points.count()
```

![output](images/grouping-and-sorting_1.png)

`groupby()` created a group of reviews which allotted the same point values to the given wines. Then, for each of these groups, we grabbed the `points()` column and counted how many times it appeared. `value_counts()` is just a shortcut to this `groupby()` operation.

```python
reviews.groupby('points').price.min()
```

![output](images/grouping-and-sorting_2.png)

You can think of each group we generate as being a slice of our DataFrame containing only data with values that match.

```python
reviews.groupby('winery').apply(lambda df: df.title.iloc[0])
reviews.groupby(['country', 'province']).apply(lambda df: df.loc[df.points.idxmax()])
```

![output](images/grouping-and-sorting_3.png)

![output](images/grouping-and-sorting_4.png)

`agg()` lets you run a bunch of different functions on your DataFrame simultaneously.

```python
reviews.groupby(['country']).price.agg([len, min, max])
```

![output](images/grouping-and-sorting_5.png)

## **Multi-indexes**

A **multi-index** differs from a regular index in that it has multiple levels.

```python
countries_reviewed = reviews.groupby(['country', 'province']).description.agg([len])
```

The multi-index method you will use most often is the one for converting back to a regular index, the `reset_index()` method:

```python
countries_reviewed.reset_index()
```

![output](images/grouping-and-sorting_7.png)

## **Sorting**

Grouping returns data in index order, not in value order.

```python
countries_reviewed = countries_reviewed.reset_index()
countries_reviewed.sort_values(by='len')
countries_reviewed.sort_values(by='len', ascending=False)
countries_reviewed.sort_index()
countries_reviewed.sort_values(by=['country', 'len'])
```

![output](images/grouping-and-sorting_8.png)

![output](images/grouping-and-sorting_9.png)

![output](images/grouping-and-sorting_10.png)

![output](images/grouping-and-sorting_11.png)

`sort_values()` defaults to an ascending sort, where the lowest values go first.

To sort by index values, use the companion method `sort_index()`.

# **Data Types and Missing Values**

## **Dtypes**

The data type for a column in a DataFrame or a Series is known as the **dtype**.

```python
reviews.price.dtype      # dtype('float64')
reviews.dtypes           # dtype of every column
```

![output](images/data-types-and-missing-values_1.png)

Columns consisting entirely of strings do not get their own type; they are instead given the `object` type.

It's possible to convert a column of one type into another wherever such a conversion makes sense by using the `astype()` function.

```python
reviews.points.astype('float64')
```

![output](images/data-types-and-missing-values_2.png)

## **Missing data**

Entries missing values are given the value `NaN`, short for "Not a Number". For technical reasons these `NaN` values are always of the `float64` dtype.

```python
reviews[pd.isnull(reviews.country)]
```

![output](images/data-types-and-missing-values_3.png)

`fillna()` provides a few different strategies for mitigating such data.

```python
reviews.region_2.fillna("Unknown")
```

![output](images/data-types-and-missing-values_4.png)

Fill each missing value with the first non-null value that appears sometime after the given record in the database. This is known as the **backfill strategy**.

```python
reviews.taster_twitter_handle.replace("@kerinokeefe", "@kerino")
```

![output](images/data-types-and-missing-values_5.png)

The `replace()` method is handy for replacing missing data which is given some kind of sentinel value in the dataset: things like "Unknown", "Undisclosed", "Invalid", and so on.

# **Renaming and Combining**

## **Renaming**

`rename()` lets you change index names and/or column names.

```python
reviews.rename(columns={'points': 'score'})
reviews.rename(index={0: 'firstEntry', 1: 'secondEntry'})
```

![output](images/renaming-and-combining_1.png)

![output](images/renaming-and-combining_2.png)

You'll probably rename columns very often, but rename index values very rarely. For that, `set_index()` is usually more convenient.

```python
reviews.rename_axis("wines", axis='rows').rename_axis("fields", axis='columns')
```

![output](images/renaming-and-combining_3.png)

## **Combining**

Pandas has three core methods for doing this. In order of increasing complexity, these are `concat()`, `join()`, and `merge()`.

The simplest combining method is `concat()`. Given a list of elements, this function will smush those elements together along an axis.

```python
canadian_youtube = pd.read_csv("../input/youtube-new/CAvideos.csv")
british_youtube = pd.read_csv("../input/youtube-new/GBvideos.csv")

pd.concat([canadian_youtube, british_youtube])
```

![output](images/renaming-and-combining_4.png)

`join()` lets you combine different DataFrame objects which have an index in common.

```python
left = canadian_youtube.set_index(['title', 'trending_date'])
right = british_youtube.set_index(['title', 'trending_date'])

left.join(right, lsuffix='_CAN', rsuffix='_UK')
```

![output](images/renaming-and-combining_5.png)

The `lsuffix` and `rsuffix` parameters are necessary here because the data has the same column names in both British and Canadian datasets.

# **Personal Conclusion**

- Pandas has two main objects: the **DataFrame** (a table) and the **Series** (one column). I can think of a DataFrame as many Series put together.
- I can read a CSV file with `pd.read_csv()` and check it quickly with `shape` and `head()`.
- `iloc` selects by position and `loc` selects by label. I need to be careful because `iloc[0:10]` gives 10 rows but `loc[0:10]` gives 11 rows.
- **Conditional selection** with `&`, `|`, `isin` and `notnull` is very useful to filter the data I need.
- `map()` and `apply()` do not change the original data, they return a new one. Built-in operators like `-` and `+` are faster, so I should use them when I can.
- `groupby()` with `agg()` is a powerful way to summarize data by group. After that, I can use `reset_index()` and `sort_values()` to make the result easy to read.
- Missing values are `NaN`. I can find them with `isnull()` and fix them with `fillna()` or `replace()`.
- When I have many tables, I can use `concat()` if they have the same columns, and `join()` if they have the same index.
