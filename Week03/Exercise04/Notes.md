# Exercise 04 - Data Visualization

Course: https://www.kaggle.com/learn/data-visualization

# **Hello, Seaborn**

## **Welcome to Data Visualization!**

Learn how to take your data visualizations to the next level with **seaborn**, a powerful but easy-to-use data visualization tool.

![charts preview](images/54BoIBW.png)

## **Your coding environment**

- text,
- code (which is always contained inside a gray box called a **code cell**), and
- code output.

We refer to these pages as **Jupyter notebooks** (or, often just **notebooks**).

## **Set up the notebook**

There are a few lines of code that you'll need to run at the top of every notebook to set up your coding environment.

```python
import pandas as pd
pd.plotting.register_matplotlib_converters()
import matplotlib.pyplot as plt
%matplotlib inline
import seaborn as sns
print("Setup Complete")
```

## **Load the data**

![fifa csv](images/W0E7GjV.png)

- begin by specifying the location (or **filepath**) where the dataset can be accessed, and then
- use the filepath to load the contents of the dataset into the notebook.

```python
# Path of the file to read
fifa_filepath = "../input/fifa.csv"

# Read the file into a variable fifa_data
fifa_data = pd.read_csv(fifa_filepath, index_col="Date", parse_dates=True)
```

- `fifa_filepath` - The filepath for the dataset always needs to be provided first.
- `index_col="Date"` - When we load the dataset, we want each entry in the first column to denote a different row.
- `parse_dates=True` - This tells the notebook to understand the each row label as a date.

**Comments**: lines preceded by a pound sign (`#`) are completely ignored by the computer when the code is run.

## **Examine the data**

```python
# Print the first 5 rows of the data
fifa_data.head()
```

![output](images/hello-seaborn_1.png)

## **Plot the data**

In many cases, you'll only need one line of code to make a chart!

```python
# Set the width and height of the figure
plt.figure(figsize=(16,6))

# Line chart showing how FIFA rankings evolved over time
sns.lineplot(data=fifa_data)
```

![output](images/hello-seaborn_2.png)

# **Line Charts**

## **Select a dataset**

The dataset tracks global daily streams on the music streaming service Spotify.

![spotify csv](images/GAGf6Td.png)

## **Load the data**

```python
spotify_filepath = "../input/spotify.csv"
spotify_data = pd.read_csv(spotify_filepath, index_col="Date", parse_dates=True)
```

## **Examine the data**

```python
spotify_data.head()
spotify_data.tail()
```

![output](images/line-charts_1.png)

![output](images/line-charts_2.png)

Empty entries will appear as `NaN`, which is short for "Not a Number".

## **Plot the data**

```python
# Line chart showing daily global streams of each song
sns.lineplot(data=spotify_data)
```

![output](images/line-charts_3.png)

- `sns.lineplot` tells the notebook that we want to create a line chart. Every command that you learn about in this course will start with `sns`, which indicates that the command comes from the seaborn package.
- `data=spotify_data` selects the data that will be used to create the chart.

```python
# Set the width and height of the figure
plt.figure(figsize=(14,6))

# Add title
plt.title("Daily Global Streams of Popular Songs in 2017-2018")

# Line chart showing daily global streams of each song
sns.lineplot(data=spotify_data)
```

![output](images/line-charts_4.png)

The first line of code sets the size of the figure to 14 inches (in width) by 6 inches (in height).

The second line of code sets the title of the figure.

## **Plot a subset of the data**

```python
list(spotify_data.columns)
```

![output](images/line-charts_5.png)

```python
plt.figure(figsize=(14,6))
plt.title("Daily Global Streams of Popular Songs in 2017-2018")

# Line chart showing daily global streams of 'Shape of You'
sns.lineplot(data=spotify_data['Shape of You'], label="Shape of You")

# Line chart showing daily global streams of 'Despacito'
sns.lineplot(data=spotify_data['Despacito'], label="Despacito")

# Add label for horizontal axis
plt.xlabel("Date")
```

![output](images/line-charts_6.png)

- To plot only a single column, we use this format with putting the name of the column in single quotes and enclosing it in square brackets.
- We also add `label="Shape of You"` to make the line appear in the legend and set its corresponding label.

# **Bar Charts and Heatmaps**

## **Select a dataset**

A dataset from the US Department of Transportation that tracks flight delays.

![flight delays csv](images/5nYs9se.png)

Each entry shows the average arrival delay (in minutes) for a different airline and month (all in year 2015).

## **Load the data**

```python
flight_filepath = "../input/flight_delays.csv"
flight_data = pd.read_csv(flight_filepath, index_col="Month")
```

Since the row labels (from the `'Month'` column) don't correspond to dates, we don't add `parse_dates=True` in the parentheses.

## **Bar chart**

```python
plt.figure(figsize=(10,6))
plt.title("Average Arrival Delay for Spirit Airlines Flights, by Month")

# Bar chart showing average arrival delay for Spirit Airlines flights by month
sns.barplot(x=flight_data.index, y=flight_data['NK'])

# Add label for vertical axis
plt.ylabel("Arrival delay (in minutes)")
```

![output](images/bar-charts-and-heatmaps_2.png)

- `sns.barplot` - This tells the notebook that we want to create a bar chart.
- `x=flight_data.index` - This determines what to use on the horizontal axis.
- `y=flight_data['NK']` - This sets the column in the data that will be used to determine the height of each bar.

**Important Note:** You must select the indexing column with `flight_data.index`, and it is not possible to use `flight_data['Month']` (which will return an error).

## **Heatmap**

Each cell is color-coded according to its corresponding value.

```python
plt.figure(figsize=(14,7))
plt.title("Average Arrival Delay for Each Airline, by Month")

# Heatmap showing average arrival delay for each airline by month
sns.heatmap(data=flight_data, annot=True)

plt.xlabel("Airline")
```

![output](images/bar-charts-and-heatmaps_3.png)

- `sns.heatmap` - This tells the notebook that we want to create a heatmap.
- `data=flight_data` - This tells the notebook to use all of the entries in `flight_data` to create the heatmap.
- `annot=True` - This ensures that the values for each cell appear on the chart.

The months toward the end of the year (especially months 9-11) appear relatively dark for all airlines. This suggests that airlines are better (on average) at keeping schedule during these months!

# **Scatter Plots**

## **Load and examine the data**

A (synthetic) dataset of insurance charges.

![insurance csv](images/1nmy2YO.png)

```python
insurance_filepath = "../input/insurance.csv"
insurance_data = pd.read_csv(insurance_filepath)
insurance_data.head()
```

![output](images/scatter-plots_1.png)

## **Scatter plots**

```python
sns.scatterplot(x=insurance_data['bmi'], y=insurance_data['charges'])
```

![output](images/scatter-plots_2.png)

The scatterplot above suggests that body mass index (BMI) and insurance charges are **positively correlated**.

To double-check the strength of this relationship, you might like to add a **regression line**, or the line that best fits the data.

```python
sns.regplot(x=insurance_data['bmi'], y=insurance_data['charges'])
```

![output](images/scatter-plots_3.png)

## **Color-coded scatter plots**

We can use scatter plots to display the relationships between (not two, but...) three variables! One way of doing this is by color-coding the points.

```python
sns.scatterplot(x=insurance_data['bmi'], y=insurance_data['charges'], hue=insurance_data['smoker'])
```

![output](images/scatter-plots_4.png)

While nonsmokers to tend to pay slightly more with increasing BMI, smokers pay MUCH more.

```python
sns.lmplot(x="bmi", y="charges", hue="smoker", data=insurance_data)
```

![output](images/scatter-plots_5.png)

The `sns.lmplot` command works slightly differently:

- we set `x="bmi"` to specify the name of the column only.
- We specify the dataset with `data=insurance_data`.

**Categorical scatter plot**, built with the `sns.swarmplot` command:

```python
sns.swarmplot(x=insurance_data['smoker'],
              y=insurance_data['charges'])
```

![output](images/scatter-plots_6.png)

- on average, non-smokers are charged less than smokers, and
- the customers who pay the most are smokers; whereas the customers who pay the least are non-smokers.

# **Distributions**

## **Select a dataset**

A dataset of 150 different flowers, or 50 each from three different species of iris.

![iris csv](images/RcxYYBA.png)

```python
iris_filepath = "../input/iris.csv"
iris_data = pd.read_csv(iris_filepath, index_col="Id")
iris_data.head()
```

![output](images/distributions_1.png)

## **Histograms**

```python
sns.histplot(iris_data['Petal Length (cm)'])
```

![output](images/distributions_2.png)

## **Density plots**

A **kernel density estimate (KDE)** plot: you can think of it as a smoothed histogram.

Setting `shade=True` colors the area below the curve.

```python
sns.kdeplot(data=iris_data['Petal Length (cm)'], shade=True)
```

![output](images/distributions_3.png)

## **2D KDE plots**

We can create a two-dimensional (2D) KDE plot with the `sns.jointplot` command.

```python
sns.jointplot(x=iris_data['Petal Length (cm)'], y=iris_data['Sepal Width (cm)'], kind="kde")
```

![output](images/distributions_4.png)

- the curve at the top of the figure is a KDE plot for the data on the x-axis, and
- the curve on the right of the figure is a KDE plot for the data on the y-axis.

## **Color-coded plots**

- `data=` provides the name of the variable that we used to read in the data
- `x=` sets the name of column with the data we want to plot
- `hue=` sets the column we'll use to split the data into different histograms

```python
# Histograms for each species
sns.histplot(data=iris_data, x='Petal Length (cm)', hue='Species')
plt.title("Histogram of Petal Lengths, by Species")

# KDE plots for each species
sns.kdeplot(data=iris_data, x='Petal Length (cm)', hue='Species', shade=True)
plt.title("Distribution of Petal Lengths, by Species")
```

![output](images/distributions_5.png)

![output](images/distributions_6.png)

If the petal length of an iris flower is less than 2 cm, it's most likely to be Iris setosa!

# **Choosing Plot Types and Custom Styles**

## **What have you learned?**

![chart types](images/LPWH19I.png)

- **Trends** - A trend is defined as a pattern of change.
  - `sns.lineplot` - Line charts are best to show trends over a period of time, and multiple lines can be used to show trends in more than one group.
- **Relationship** - There are many different chart types that you can use to understand relationships between variables in your data.
  - `sns.barplot` - Bar charts are useful for comparing quantities corresponding to different groups.
  - `sns.heatmap` - Heatmaps can be used to find color-coded patterns in tables of numbers.
  - `sns.scatterplot` - Scatter plots show the relationship between two continuous variables; if color-coded, we can also show the relationship with a third categorical variable.
  - `sns.regplot` - Including a regression line in the scatter plot makes it easier to see any linear relationship between two variables.
  - `sns.lmplot` - This command is useful for drawing multiple regression lines, if the scatter plot contains multiple, color-coded groups.
  - `sns.swarmplot` - Categorical scatter plots show the relationship between a continuous variable and a categorical variable.
- **Distribution** - We visualize distributions to show the possible values that we can expect to see in a variable, along with how likely they are.
  - `sns.histplot` - Histograms show the distribution of a single numerical variable.
  - `sns.kdeplot` - KDE plots (or 2D KDE plots) show an estimated, smooth distribution of a single numerical variable (or two numerical variables).
  - `sns.jointplot` - This command is useful for simultaneously displaying a 2D KDE plot with the corresponding KDE plots for each individual variable.

## **Changing styles with seaborn**

```python
# Change the style of the figure to the "dark" theme
sns.set_style("dark")

plt.figure(figsize=(12,6))
sns.lineplot(data=spotify_data)
```

![output](images/choosing-plot-types-and-custom-styles_2.png)

Seaborn has five different themes: (1)`"darkgrid"`, (2)`"whitegrid"`, (3)`"dark"`, (4)`"white"`, and (5)`"ticks"`.

# **Final Project**

## **Kaggle Datasets**

https://www.kaggle.com/datasets

![kaggle datasets](images/S2QaXfW.png)

There are many different file types on Kaggle Datasets, including CSV files, but also more exotic file types such as JSON, SQLite, and BigQuery.

To search for a specific dataset, use the search bar at the top of the screen.

![search dataset](images/DlVOsKS.png)

## **Use your own dataset**

Return to kaggle.com/datasets, and click on the "New Dataset" button in the top left corner.

The Kaggle Datasets platform will automatically convert any tabular data that you have to a CSV file.

# **Creating Your Own Notebooks**

## **Workflow**

Navigate to https://www.kaggle.com/code, then in the top left corner, click on **[+ New Notebook]**.

![new notebook](images/kw9cct2.png)

Check the language of the notebook by selecting **File > Language**. If it's not Python, change the language to Python now.

The next step is to attach a dataset, before writing code to visualize it. Then, once you have generated a figure, you need only save it as an image file.

# **Personal Conclusion**

- **Seaborn** makes charts very easy. Most of the time I only need one line of code, like `sns.lineplot(data=...)`, and I can add a title, a size and axis labels with `plt`.
- When I load a CSV file, I should set `index_col` and use `parse_dates=True` if the index is a date. After that, I can only get the index column with `.index`, not with `['Month']`.
- I learned to choose the chart by the question I want to answer:
  - **Trends** over time: line chart.
  - **Relationship** between variables: bar chart, heatmap, scatter plot, regression line, swarm plot.
  - **Distribution** of a variable: histogram, KDE plot, joint plot.
- The `hue` parameter is very useful. It adds a third variable by color, so I can compare groups (for example smokers and non-smokers) in the same chart.
- A chart helps me see patterns that are hard to see in a table, like the dark months in the flight delay heatmap, or the iris species that is easy to separate by petal length.
- I can change the look of all charts with `sns.set_style()`. In the future, I want to use Kaggle Datasets to find my own data and make charts for my projects.
