# pandas: Series

## Title (pick one; first = recommended)

1. pandas Series in 60 seconds: labels vs positions #Shorts  (recommended)
2. pandas Series visualized: values with an index #Shorts
3. Why s[2] raises KeyError in pandas 3 #Shorts

## Description

```
How pd.Series works: a one-dimensional array of values where every value carries an index label. Labels and positions are different things, so use iloc for positions and loc for labels; in pandas 3, s[2] on a text index raises KeyError.

Quiz: s = pd.Series([3, 5, 2, 7], index=['Paris', 'Tokyo', 'Lima', 'Oslo']). What is s.iloc[2]?
A) 2  B) 5  C) 'Lima'  D) KeyError
(answer in the video)

Gotcha: s[2] is a label lookup now. s[2] → KeyError: no label 2; s.iloc[2] → 2: the value at position 2.

Try it yourself: https://matrixview-puce.vercel.app/pandas/create-inspect/Series?tab=animate

pd.Series([3, 5, 2, 7], index=['Paris', 'Tokyo', 'Lima', 'Oslo'], dtype='int64')

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas Series, pd.Series, pandas index, iloc, loc, KeyError, pandas 3, data analysis, pandas, DataFrame, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: s = pd.Series([3, 5, 2, 7], index=['Paris', 'Tokyo', 'Lima', 'Oslo']). What is s.iloc[2]? A) 2  B) 5  C) 'Lima'  D) KeyError Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/Series.jpg
- Video: frontend/public/reels/pandas/Series.mp4


---

# pandas: agg

## Title (pick one; first = recommended)

1. pandas agg in 60 seconds: many stats at once #Shorts  (recommended)
2. pandas df.agg(['sum', 'mean']) visualized #Shorts
3. pandas agg: string vs list gives a different shape #Shorts

## Description

```
How df.agg works with a list: each function runs on every column and becomes one row of the result, so a four by three score table becomes two by three. A single string returns a Series; a list returns a DataFrame, even with one function.

Quiz: df is (4, 3). What is df.agg(['sum', 'mean']).shape?
A) (4, 2)  B) (2, 3)  C) (3, 2)  D) (2, 4)
(answer in the video)

Gotcha: A string gives a Series, a list a table. df.agg('sum') → Series, shape (3,); df.agg(['sum']) → DataFrame, shape (1, 3).

Try it yourself: https://matrixview-puce.vercel.app/pandas/aggregate/agg?tab=animate

df.agg(['sum', 'mean'])

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas agg, aggregate, pandas sum, pandas mean, summary statistics, DataFrame, python pandas, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: df is (4, 3). What is df.agg(['sum', 'mean']).shape? A) (4, 2)  B) (2, 3)  C) (3, 2)  D) (2, 4) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/agg.jpg
- Video: frontend/public/reels/pandas/agg.mp4


---

# pandas: apply

## Title (pick one; first = recommended)

1. pandas apply in 60 seconds: one value per column #Shorts  (recommended)
2. pandas apply axis=0 vs axis=1, visualized #Shorts
3. What does df.apply return? pandas quiz #Shorts

## Description

```
How df.apply works: with axis=0 each column is passed to your function as a Series, and a function that returns one number gives one value per column. Here the range of each subject's scores: math 26, physics 23, chem 29. Pass axis=1 to get one value per row instead.

Quiz: df.apply(lambda s: s.max() - s.min()) on a 4 × 3 score table. What is the value for chem?
A) 13  B) 16  C) 88  D) 29
(answer in the video)

Gotcha: axis=0 is per column. df.apply(f) → f gets each column: 3 results; df.apply(f, axis=1) → f gets each row: 4 results.

Try it yourself: https://matrixview-puce.vercel.app/pandas/transform/apply?tab=animate

df.apply(lambda s: s.max() - s.min(), axis=0)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas apply, apply axis, lambda, DataFrame apply, column aggregation, pandas Series, DataFrame, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: df.apply(lambda s: s.max() - s.min()) on a 4 × 3 score table. What is the value for chem? A) 13  B) 16  C) 88  D) 29 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/apply.jpg
- Video: frontend/public/reels/pandas/apply.mp4


---

# pandas: assign

## Title (pick one; first = recommended)

1. pandas assign in 60 seconds: add computed columns #Shorts  (recommended)
2. pandas df.assign visualized: where does 8.25 come from? #Shorts
3. pandas assign: why you need a lambda #Shorts

## Description

```
How df.assign works: each keyword adds a column computed from existing ones, and returns a new DataFrame with the rows unchanged. Inside one assign, use a lambda to refer to a column created earlier in the same call.

Quiz: Row 0 has units 3 and price 2.5. With revenue = units * price and with_tax = revenue * 1.1, what is row 0's with_tax?
A) 7.5  B) 8.25  C) 3.3  D) 2.75
(answer in the video)

Gotcha: Use a lambda for new columns. with_tax=df['revenue'] * 1.1 → KeyError: 'revenue'; lambda d: d['revenue'] * 1.1 → sees revenue just made.

Try it yourself: https://matrixview-puce.vercel.app/pandas/transform/assign?tab=animate

df.assign(revenue=df['units'] * df['price'], with_tax=lambda d: d['revenue'] * (1 + 0.1))

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas assign, new column, computed column, lambda, method chaining, feature engineering, DataFrame, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: Row 0 has units 3 and price 2.5. With revenue = units * price and with_tax = revenue * 1.1, what is row 0's with_tax? A) 7.5  B) 8.25  C) 3.3  D) 2.75 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/assign.jpg
- Video: frontend/public/reels/pandas/assign.mp4


---

# pandas: astype

## Title (pick one; first = recommended)

1. pandas astype in 60 seconds: int to float #Shorts  (recommended)
2. pandas astype visualized: what changes? #Shorts
3. pandas astype(int) fails on NaN: use Int64 #Shorts

## Description

```
How df.astype works: the chosen columns are converted to a new dtype cell by cell, and the shape never changes. Casting a column with NaN to int raises; use the nullable 'Int64' dtype instead.

Quiz: units is int64: 3, 5, 2, 7. What is out['units'].tolist() after astype(float64)?
A) [3, 5, 2, 7]  B) [3.0, 5.0, 2.0, 7.0]  C) ['3', '5', '2', '7']  D) an error
(answer in the video)

Gotcha: NaN can't become a plain int. pd.Series([1, None]).astype(int) → IntCastingNaNError; .astype('Int64') → 1 and NA: nullable integers.

Try it yourself: https://matrixview-puce.vercel.app/pandas/clean/astype?tab=animate

df.astype(dict(units='float64'))

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas astype, dtype, float64, Int64, nullable integer, type conversion, DataFrame, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: units is int64: 3, 5, 2, 7. What is out['units'].tolist() after astype(float64)? A) [3, 5, 2, 7]  B) [3.0, 5.0, 2.0, 7.0]  C) ['3', '5', '2', '7']  D) an error Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/astype.jpg
- Video: frontend/public/reels/pandas/astype.mp4


---

# pandas: at

## Title (pick one; first = recommended)

1. pandas at in 60 seconds: get one cell fast #Shorts  (recommended)
2. pandas .at visualized: what comes back? #Shorts
3. pandas at vs iat: labels vs positions #Shorts

## Description

```
How df.at works: one row label and one column name pick exactly one cell, returned as a plain scalar. at uses labels like loc; for integer positions use iat.

Quiz: df is indexed by name, columns id, city, age. What does df.at['Chen', 'age'] return?
A) 3  B) Paris  C) a one-row DataFrame  D) 45
(answer in the video)

Gotcha: at uses labels; iat uses positions. df.at[2, 'age'] → KeyError: 2; df.iat[2, 2] → 45: row 2, column 2.

Try it yourself: https://matrixview-puce.vercel.app/pandas/select/at?tab=animate

df.at['Chen', 'age']

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas at, pandas iat, get a cell, loc vs iloc, scalar, index labels, DataFrame, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: df is indexed by name, columns id, city, age. What does df.at['Chen', 'age'] return? A) 3  B) Paris  C) a one-row DataFrame  D) 45 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/at.jpg
- Video: frontend/public/reels/pandas/at.mp4


---

# pandas: between

## Title (pick one; first = recommended)

1. pandas between in 60 seconds: ends included #Shorts  (recommended)
2. pandas Series.between visualized: how many True? #Shorts
3. pandas between: swap the bounds and get all False #Shorts

## Description

```
How Series.between works: each value is tested against a low and high bound, giving a True/False Series of the same length. Both ends are included by default. Put the low bound first: reversed bounds silently give all False.

Quiz: s is units 3, 5, 2, 7, 4, 1. How many True values does s.between(2, 5) give?
A) 2  B) 4  C) 3  D) 6
(answer in the video)

Gotcha: Low bound first. s.between(5, 2) → all False, no error; s.between(2, 5) → 4 True.

Try it yourself: https://matrixview-puce.vercel.app/pandas/select/between?tab=animate

s.between(2, 5, inclusive='both')

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas between, boolean mask, range filter, inclusive, pandas Series, filter rows, DataFrame, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: s is units 3, 5, 2, 7, 4, 1. How many True values does s.between(2, 5) give? A) 2  B) 4  C) 3  D) 6 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/between.jpg
- Video: frontend/public/reels/pandas/between.mp4


---

# pandas: clip

## Title (pick one; first = recommended)

1. pandas clip in 60 seconds: cap values to a range #Shorts  (recommended)
2. pandas clip visualized: which cells change? #Shorts
3. pandas clip: the first argument is the lower bound #Shorts

## Description

```
How df.clip works: values below the lower bound are raised to it and values above the upper bound are lowered to it; every other cell is unchanged and the shape stays the same. Here six scores move into 70 to 85. A single positional argument is the lower bound, so use upper= to cap.

Quiz: df is a 5 × 3 score table. How many cells does df.clip(lower=70, upper=85) change?
A) 4  B) 5  C) 6  D) 7
(answer in the video)

Gotcha: The first argument is lower. df.clip(85) → every score becomes ≥ 85; df.clip(upper=85) → caps scores at 85.

Try it yourself: https://matrixview-puce.vercel.app/pandas/transform/clip?tab=animate

df.clip(lower=70, upper=85)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas clip, cap values, outliers, winsorize, lower upper bound, data cleaning, DataFrame, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: df is a 5 × 3 score table. How many cells does df.clip(lower=70, upper=85) change? A) 4  B) 5  C) 6  D) 7 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/clip.jpg
- Video: frontend/public/reels/pandas/clip.mp4


---

# pandas: combine_first

## Title (pick one; first = recommended)

1. pandas combine_first in 60 seconds: patch the holes #Shorts  (recommended)
2. pandas combine_first visualized #Shorts
3. pandas combine_first: order matters #Shorts

## Description

```
How df.combine_first works: the result keeps every value of the calling table and fills only its NaN cells from the other table, aligned by index and column. The shape is the union of both. Swap the order and the other table wins.

Quiz: sales units row 2 is NaN; estimates has 3.0 there. What is out.loc[2, 'units']?
A) NaN  B) 5.0  C) 4.0  D) 3.0
(answer in the video)

Gotcha: The caller wins every conflict. estimates.combine_first(sales) → row 0 units 4.0: estimates win; sales.combine_first(estimates) → row 0 units 3.0: sales win.

Try it yourself: https://matrixview-puce.vercel.app/pandas/combine/combine_first?tab=animate

sales.combine_first(estimates)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas combine_first, fill missing values, NaN, patch data, fillna, align, DataFrame, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: sales units row 2 is NaN; estimates has 3.0 there. What is out.loc[2, 'units']? A) NaN  B) 5.0  C) 4.0  D) 3.0 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/combine_first.jpg
- Video: frontend/public/reels/pandas/combine_first.mp4


---

# pandas: concat_columns

## Title (pick one; first = recommended)

1. pandas concat axis=1 in 60 seconds: how many rows? #Shorts  (recommended)
2. pd.concat side by side visualized #Shorts
3. pandas concat axis=1 aligns on the index #Shorts

## Description

```
How pd.concat(axis=1) works: tables are placed side by side and rows are matched by index label, not position. Labels missing on one side get NaN, which can turn int columns into floats. join='inner' keeps only shared labels.

Quiz: people has index 1–4, contacts has 2, 3, 5. How many rows does pd.concat([people, contacts], axis=1) have?
A) 4  B) 5  C) 3  D) 7
(answer in the video)

Gotcha: NaN turns age into floats. out['age'].dtype → float64: id 5 has no age; join='inner' → 2 rows: ids 2 and 3 only.

Try it yourself: https://matrixview-puce.vercel.app/pandas/combine/concat_columns?tab=animate

pd.concat([people, contacts], axis=1, join='outer')

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas concat, pd.concat, axis=1, index alignment, outer join, NaN, DataFrame, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: people has index 1–4, contacts has 2, 3, 5. How many rows does pd.concat([people, contacts], axis=1) have? A) 4  B) 5  C) 3  D) 7 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/concat_columns.jpg
- Video: frontend/public/reels/pandas/concat_columns.mp4


---

# pandas: concat_rows

## Title (pick one; first = recommended)

1. pandas concat in 60 seconds: stacking rows #Shorts  (recommended)
2. pd.concat visualized: where do the NaNs come from? #Shorts
3. pandas concat: duplicate index labels #Shorts

## Description

```
How pd.concat stacks rows: the tables are placed one under the other and lined up by column name. Columns only one side has are filled with NaN on the other. The old index labels are kept, so pass ignore_index=True to renumber.

Quiz: people is (4, 4), newcomers is (3, 4), with 3 shared columns. What is pd.concat([people, newcomers]).shape?
A) (7, 4)  B) (4, 5)  C) (7, 8)  D) (7, 5)
(answer in the video)

Gotcha: Labels repeat after concat. out.loc[0] → 2 rows: Ana and Gus; ignore_index=True → labels 0 to 6, all unique.

Try it yourself: https://matrixview-puce.vercel.app/pandas/combine/concat_rows?tab=animate

pd.concat([people, newcomers], ignore_index=False, join='outer')

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas concat, pd.concat, append rows, stack DataFrames, ignore_index, NaN, DataFrame, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: people is (4, 4), newcomers is (3, 4), with 3 shared columns. What is pd.concat([people, newcomers]).shape? A) (7, 4)  B) (4, 5)  C) (7, 8)  D) (7, 5) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/concat_rows.jpg
- Video: frontend/public/reels/pandas/concat_rows.mp4


---

# pandas: corr

## Title (pick one; first = recommended)

1. pandas corr in 60 seconds: a correlation matrix #Shorts  (recommended)
2. pandas df.corr() visualized #Shorts
3. pandas corr: pearson vs spearman #Shorts

## Description

```
How df.corr works: every pair of columns is compared across the rows, giving a square table with one row and column per variable and 1 on the diagonal. Four students by three subjects give three by three. Pearson measures straight-line links; spearman compares ranks.

Quiz: df is (4, 3): math, physics, chem. What is df.corr().shape?
A) (4, 4)  B) (3, 3)  C) (4, 3)  D) (1, 3)
(answer in the video)

Gotcha: Pearson ≠ rank correlation. df.corr() → math–physics: 0.81; df.corr('spearman') → math–physics: 0.6 (ranks).

Try it yourself: https://matrixview-puce.vercel.app/pandas/aggregate/corr?tab=animate

df.corr(method='pearson')

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas corr, correlation matrix, pearson, spearman, statistics, DataFrame, python pandas, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: df is (4, 3): math, physics, chem. What is df.corr().shape? A) (4, 4)  B) (3, 3)  C) (4, 3)  D) (1, 3) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/corr.jpg
- Video: frontend/public/reels/pandas/corr.mp4


---

# pandas: count

## Title (pick one; first = recommended)

1. pandas count in 60 seconds: why it isn't the row count #Shorts  (recommended)
2. pandas count vs size vs len, visualized #Shorts
3. pandas count skips NaN #Shorts

## Description

```
How df.count works: for each column it counts the cells that are not missing, so a six-row table with one hole in units gives 5 for units and 6 for full columns. To count rows including missing values, use size or len.

Quiz: 6 rows; units has one NaN. What is df.count()['units']?
A) 6  B) 5  C) 4  D) 1
(answer in the video)

Gotcha: count skips NaN; size doesn't. df['units'].count() → 5: the hole is skipped; df['units'].size → 6: every row.

Try it yourself: https://matrixview-puce.vercel.app/pandas/aggregate/count?tab=animate

df.count(axis='index')

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas count, count, size, missing values, NaN, DataFrame, python pandas, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: 6 rows; units has one NaN. What is df.count()['units']? A) 6  B) 5  C) 4  D) 1 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/count.jpg
- Video: frontend/public/reels/pandas/count.mp4


---

# pandas: crosstab

## Title (pick one; first = recommended)

1. pandas crosstab in 60 seconds: count pairs in a grid #Shorts  (recommended)
2. pandas crosstab visualized #Shorts
3. pandas crosstab: values needs aggfunc #Shorts

## Description

```
How pd.crosstab works: one key becomes the rows, the other the columns, and each cell counts the rows with that pair. Ten sales give a three by three grid where Paris/tea is 2. To sum a column instead, pass values together with aggfunc.

Quiz: What is pd.crosstab(df['city'], df['product']).loc['Paris', 'tea']?
A) 1  B) 2  C) 8  D) 3
(answer in the video)

Gotcha: crosstab counts unless you aggregate. values=df['units'] → ValueError without aggfunc; aggfunc='sum' → Paris/tea: 3 + 5 = 8.

Try it yourself: https://matrixview-puce.vercel.app/pandas/aggregate/crosstab?tab=animate

pd.crosstab(df['city'], df['product'], margins=False)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas crosstab, crosstab, contingency table, frequency table, pivot table, aggfunc, DataFrame, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: What is pd.crosstab(df['city'], df['product']).loc['Paris', 'tea']? A) 1  B) 2  C) 8  D) 3 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/crosstab.jpg
- Video: frontend/public/reels/pandas/crosstab.mp4


---

# pandas: cummax

## Title (pick one; first = recommended)

1. pandas cummax in 60 seconds: the running maximum #Shorts  (recommended)
2. pandas cummax visualized: highest value so far #Shorts
3. pandas cummax vs rolling max #Shorts

## Description

```
How df.cummax works: each row holds the largest value seen from the top down to that row, so the result only rises or stays flat. Seven temperatures give seven running highs. For the maximum of a recent window only, use rolling(n).max() instead.

Quiz: df.temp is 12, 14.5, 13, 17.5, 16, 19, 18.5. What is the March 3 row of df.cummax()?
A) 14.5  B) 13.0  C) 12.0  D) 27.5
(answer in the video)

Gotcha: cummax never forgets. df.cummax() → …, 19.0, 19.0 forever; df.rolling(3).max() → max of the last 3 rows only.

Try it yourself: https://matrixview-puce.vercel.app/pandas/transform/cummax?tab=animate

df.cummax()

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas cummax, running maximum, cumulative max, rolling max, time series, window functions, DataFrame, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: df.temp is 12, 14.5, 13, 17.5, 16, 19, 18.5. What is the March 3 row of df.cummax()? A) 14.5  B) 13.0  C) 12.0  D) 27.5 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/cummax.jpg
- Video: frontend/public/reels/pandas/cummax.mp4


---

# pandas: cumsum

## Title (pick one; first = recommended)

1. pandas cumsum in 60 seconds: running totals #Shorts  (recommended)
2. pandas cumsum visualized: a running total row by row #Shorts
3. pandas cumsum with NaN: what happens? #Shorts

## Description

```
How cumsum works: each row holds the sum of every value up to and including it, so units 3, 5, 2, 7, 4, 1 become 3, 8, 10, 17, 21, 22. The last value equals the column's total. A NaN is skipped but its own row stays NaN; fill it with 0 first for a continuous line.

Quiz: df['units'] is 3, 5, 2, 7, 4, 1. What is the last value of df['units'].cumsum()?
A) 1  B) 22  C) 21  D) 7
(answer in the video)

Gotcha: NaN rows stay NaN. s.cumsum() → 1, NaN, 2 → 1, NaN, 3; s.fillna(0).cumsum() → 1, 1, 3.

Try it yourself: https://matrixview-puce.vercel.app/pandas/transform/cumsum?tab=animate

df['units'].cumsum()

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas cumsum, running total, cumulative sum, expanding, NaN, time series, pandas Series, data analysis, pandas, DataFrame, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: df['units'] is 3, 5, 2, 7, 4, 1. What is the last value of df['units'].cumsum()? A) 1  B) 22  C) 21  D) 7 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/cumsum.jpg
- Video: frontend/public/reels/pandas/cumsum.mp4


---

# pandas: cut

## Title (pick one; first = recommended)

1. pandas cut in 60 seconds: turn numbers into bins #Shorts  (recommended)
2. pandas pd.cut age bands, visualized #Shorts
3. pandas cut: why the lowest value becomes NaN #Shorts

## Description

```
How pd.cut works: each number is placed in the bin whose edges contain it, and the result is an ordered categorical with one label per value. Bins are right-closed by default, so a value equal to the lowest edge becomes NaN unless you pass include_lowest=True.

Quiz: Ages 34, 28, 45, 23, 39, 31. How many fall in (30, 40]?
A) 1  B) 2  C) 4  D) 3
(answer in the video)

Gotcha: The lowest edge is excluded. pd.cut([0, 30], bins) → 0 → NaN, 30 → (0, 30]; include_lowest=True → 0 → (-0.001, 30].

Try it yourself: https://matrixview-puce.vercel.app/pandas/aggregate/cut?tab=animate

pd.cut(s, bins=(0, 30, 40, 100), right=True)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas cut, binning, categorical, age groups, include_lowest, data cleaning, python pandas, data analysis, pandas, DataFrame, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: Ages 34, 28, 45, 23, 39, 31. How many fall in (30, 40]? A) 1  B) 2  C) 4  D) 3 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/cut.jpg
- Video: frontend/public/reels/pandas/cut.mp4


---

# pandas: describe

## Title (pick one; first = recommended)

1. pandas describe in 60 seconds: 8 stats per column #Shorts  (recommended)
2. pandas describe visualized: where each number comes from #Shorts
3. pandas std vs numpy std: why they differ #Shorts

## Description

```
How df.describe works: for every numeric column it computes count, mean, std, min, the quartiles and max, so four students with three score columns give an 8 by 3 table. Text columns are skipped, and std is the sample standard deviation (ddof=1), unlike numpy's default.

Quiz: df is 4 students: name, math, physics, chem. What is df.describe().shape?
A) (4, 4)  B) (8, 4)  C) (4, 3)  D) (8, 3)
(answer in the video)

Gotcha: std divides by n − 1. df['math'].std() → 11.90: sample std (ddof=1); np.std(df['math']) → 10.30: population (ddof=0).

Try it yourself: https://matrixview-puce.vercel.app/pandas/create-inspect/describe?tab=animate

df.describe()

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas describe, summary statistics, pandas std, standard deviation, ddof, numpy, DataFrame, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: df is 4 students: name, math, physics, chem. What is df.describe().shape? A) (4, 4)  B) (8, 4)  C) (4, 3)  D) (8, 3) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/describe.jpg
- Video: frontend/public/reels/pandas/describe.mp4


---

# pandas: diff

## Title (pick one; first = recommended)

1. pandas diff in 60 seconds: day-to-day change #Shorts  (recommended)
2. pandas diff visualized: this row minus the one above #Shorts
3. Why pandas diff turns ints into floats #Shorts

## Description

```
How df.diff works: each row is its value minus the value one row above, so seven temperatures give seven day-to-day changes and the first is NaN. That NaN makes an integer column float; fill it and cast back with astype if you need ints.

Quiz: df.temp is 12, 14.5, 13, 17.5, 16, 19, 18.5. With df.diff(1), what is the March 4 row?
A) 4.5  B) 17.5  C) -4.5  D) 30.5
(answer in the video)

Gotcha: diff turns ints into floats. pd.Series([3, 5, 2]).diff() → float64: NaN, 2.0, -3.0; .diff().fillna(0).astype(int) → int64: 0, 2, -3.

Try it yourself: https://matrixview-puce.vercel.app/pandas/transform/diff?tab=animate

df.diff(1)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas diff, difference, time series, day over day, NaN, astype, DataFrame, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: df.temp is 12, 14.5, 13, 17.5, 16, 19, 18.5. With df.diff(1), what is the March 4 row? A) 4.5  B) 17.5  C) -4.5  D) 30.5 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/diff.jpg
- Video: frontend/public/reels/pandas/diff.mp4


---

# pandas: drop_columns

## Title (pick one; first = recommended)

1. pandas drop columns in 60 seconds: what's the shape? #Shorts  (recommended)
2. pandas df.drop visualized: columns vs rows #Shorts
3. pandas drop: why you get a KeyError #Shorts

## Description

```
How df.drop(columns=...) works: the named columns are removed and every row is kept, so the shape loses columns only. Without columns= (or axis=1), drop looks for row labels and raises a KeyError.

Quiz: df is (4, 5). What is df.drop(columns=['date', 'price']).shape?
A) (4, 3)  B) (2, 5)  C) (4, 2)  D) (4, 5)
(answer in the video)

Gotcha: drop removes rows by default. df.drop(['date', 'price']) → KeyError: looks for row labels; df.drop(columns=['date', 'price']) → drops the two columns.

Try it yourself: https://matrixview-puce.vercel.app/pandas/clean/drop_columns?tab=animate

df.drop(columns=['date', 'price'])

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas drop, drop columns, KeyError, axis, select columns, clean data, DataFrame, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: df is (4, 5). What is df.drop(columns=['date', 'price']).shape? A) (4, 3)  B) (2, 5)  C) (4, 2)  D) (4, 5) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/drop_columns.jpg
- Video: frontend/public/reels/pandas/drop_columns.mp4


---

# pandas: drop_duplicates

## Title (pick one; first = recommended)

1. pandas drop_duplicates in 60 seconds: how many rows stay? #Shorts  (recommended)
2. pandas drop_duplicates visualized: subset and keep #Shorts
3. pandas drop_duplicates: every column must match #Shorts

## Description

```
How df.drop_duplicates works: a row is dropped when every column matches an earlier row, and the kept rows keep their labels. Pass subset to compare only some columns, and keep=False to drop every copy.

Quiz: Rows 0 and 2 are both Ana, Paris, free. How many rows does df.drop_duplicates() keep?
A) 3  B) 5  C) 4  D) 6
(answer in the video)

Gotcha: subset decides what counts as a copy. df.drop_duplicates('name') → 3 rows: one per name; keep=False → 4 rows: both copies of Ana go.

Try it yourself: https://matrixview-puce.vercel.app/pandas/clean/drop_duplicates?tab=animate

df.drop_duplicates(subset=None, keep='first')

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas drop_duplicates, duplicates, remove duplicates, subset, keep, clean data, DataFrame, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: Rows 0 and 2 are both Ana, Paris, free. How many rows does df.drop_duplicates() keep? A) 3  B) 5  C) 4  D) 6 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/drop_duplicates.jpg
- Video: frontend/public/reels/pandas/drop_duplicates.mp4


---

# pandas: drop_rows

## Title (pick one; first = recommended)

1. pandas drop rows in 60 seconds: remove by label #Shorts  (recommended)
2. pandas df.drop(index=...) visualized #Shorts
3. pandas drop doesn't change your DataFrame #Shorts

## Description

```
How df.drop(index=...) works: the rows with those labels are removed and the rest move up whole, keeping their labels. Columns are untouched. drop returns a new DataFrame; assign it back to keep the change.

Quiz: df is indexed Ana, Ben, Chen, Dev. What is list(df.drop(index=['Ben', 'Dev']).index)?
A) [0, 1]  B) ['Ben', 'Dev']  C) ['Ana', 'Chen']  D) ['Ana', 'Ben']
(answer in the video)

Gotcha: drop doesn't change df. df.drop(index=['Ben']) → df itself still has 4 rows; df = df.drop(index=['Ben']) → now df has 3 rows.

Try it yourself: https://matrixview-puce.vercel.app/pandas/select/drop_rows?tab=animate

df.drop(index=['Ben', 'Dev'])

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas drop, drop rows, remove rows, index labels, inplace, data cleaning, DataFrame, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: df is indexed Ana, Ben, Chen, Dev. What is list(df.drop(index=['Ben', 'Dev']).index)? A) [0, 1]  B) ['Ben', 'Dev']  C) ['Ana', 'Chen']  D) ['Ana', 'Ben'] Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/drop_rows.jpg
- Video: frontend/public/reels/pandas/drop_rows.mp4


---

# pandas: dropna

## Title (pick one; first = recommended)

1. pandas dropna in 60 seconds: which rows survive? #Shorts  (recommended)
2. pandas dropna visualized: whole rows drop #Shorts
3. pandas dropna: use subset to keep more rows #Shorts

## Description

```
How df.dropna works: any row with a missing cell is dropped whole, and the kept rows keep their original index labels. The columns are untouched. Pass subset to check only the columns that matter.

Quiz: df has NaN in rows 2, 4 and 5. What is list(df.dropna().index)?
A) [0, 1, 2]  B) [3, 4, 5]  C) [0, 1, 3]  D) [0, 1, 2, 3, 4]
(answer in the video)

Gotcha: Check only the columns you need. df.dropna() → 3 rows: any NaN drops it; df.dropna(subset=['units']) → 4 rows: only units is checked.

Try it yourself: https://matrixview-puce.vercel.app/pandas/clean/dropna?tab=animate

df.dropna(how='any', subset=None)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas dropna, missing values, NaN, subset, clean data, index labels, DataFrame, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: df has NaN in rows 2, 4 and 5. What is list(df.dropna().index)? A) [0, 1, 2]  B) [3, 4, 5]  C) [0, 1, 3]  D) [0, 1, 2, 3, 4] Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/dropna.jpg
- Video: frontend/public/reels/pandas/dropna.mp4


---

# pandas: dt_day_name

## Title (pick one; first = recommended)

1. pandas dt.day_name in 60 seconds: dates to weekdays #Shorts  (recommended)
2. pandas .dt accessor visualized: day_name #Shorts
3. pandas: Can only use .dt accessor with datetimelike values #Shorts

## Description

```
How Series.dt.day_name works: the .dt accessor reads each datetime and returns its weekday as text, keeping the same index and length, so a week from Monday 2026-01-05 gives Monday through Sunday. .dt only works on real datetimes; parse strings with pd.to_datetime first.

Quiz: s runs 2026-01-05 (a Monday) to 2026-01-11. What does s.dt.day_name() give for 2026-01-10?
A) Saturday  B) Friday  C) Sunday  D) Monday
(answer in the video)

Gotcha: .dt needs datetimes. s.astype(str).dt.day_name() → AttributeError: not datetimes; pd.to_datetime(s).dt.day_name() → parse first, then .dt.

Try it yourself: https://matrixview-puce.vercel.app/pandas/transform/dt_day_name?tab=animate

s.dt.day_name()

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas dt, day_name, weekday, datetime, to_datetime, dt accessor, time series, pandas Series, pandas, DataFrame, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: s runs 2026-01-05 (a Monday) to 2026-01-11. What does s.dt.day_name() give for 2026-01-10? A) Saturday  B) Friday  C) Sunday  D) Monday Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/dt_day_name.jpg
- Video: frontend/public/reels/pandas/dt_day_name.mp4


---

# pandas: dtypes

## Title (pick one; first = recommended)

1. pandas dtypes in 60 seconds: text is str now #Shorts  (recommended)
2. pandas dtypes visualized: one type per column #Shorts
3. pandas 3: strings are no longer object dtype #Shorts

## Description

```
How df.dtypes works: it returns one data type per column, as a Series indexed by column name. In pandas 3 text columns show str instead of object, and dtypes is an attribute, so calling it with brackets raises TypeError.

Quiz: In pandas 3, df['name'] holds Ana, Ben, Chen, Dev. What is its entry in df.dtypes?
A) object  B) str  C) string[python]  D) category
(answer in the video)

Gotcha: dtypes, not dtypes(). df.dtypes() → TypeError: not callable; df.dtypes → a Series of 5 dtypes.

Try it yourself: https://matrixview-puce.vercel.app/pandas/create-inspect/dtypes?tab=animate

df.dtypes

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas dtypes, data types, pandas 3, str dtype, object dtype, int64, DataFrame, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: In pandas 3, df['name'] holds Ana, Ben, Chen, Dev. What is its entry in df.dtypes? A) object  B) str  C) string[python]  D) category Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/dtypes.jpg
- Video: frontend/public/reels/pandas/dtypes.mp4


---

# pandas: duplicated

## Title (pick one; first = recommended)

1. pandas duplicated in 60 seconds: count the True flags #Shorts  (recommended)
2. pandas duplicated visualized: which rows are copies? #Shorts
3. pandas duplicated: the first copy is never True #Shorts

## Description

```
How df.duplicated works: each row is compared with the rows above it, and you get one True or False per row. The first copy is never flagged; keep=False flags every copy, and subset compares only some columns.

Quiz: Ana-Paris is in rows 0, 2 and 5. How many True values does df.duplicated() return?
A) 3  B) 2  C) 1  D) 0
(answer in the video)

Gotcha: the first copy is never True. df.duplicated(keep=False) → rows 0 and 2: both copies; df.duplicated('name') → rows 2, 4, 5: name only.

Try it yourself: https://matrixview-puce.vercel.app/pandas/clean/duplicated?tab=animate

df.duplicated(subset=None, keep='first')

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas duplicated, duplicates, boolean mask, keep, subset, clean data, DataFrame, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: Ana-Paris is in rows 0, 2 and 5. How many True values does df.duplicated() return? A) 3  B) 2  C) 1  D) 0 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/duplicated.jpg
- Video: frontend/public/reels/pandas/duplicated.mp4


---

# pandas: expanding_sum

## Title (pick one; first = recommended)

1. pandas expanding sum in 60 seconds: a window that grows #Shorts  (recommended)
2. pandas expanding vs rolling, visualized #Shorts
3. pandas expanding min_periods explained #Shorts

## Description

```
How df.expanding().sum() works: the window starts at the first row and grows by one row each step, so every row holds the sum of everything so far and the last row is the total, 110.5. min_periods sets how many rows are needed before a result; larger values give leading NaN.

Quiz: df.temp is 12, 14.5, 13, 17.5, 16, 19, 18.5. What is the last row of df.expanding().sum()?
A) 18.5  B) 37.5  C) 92.0  D) 110.5
(answer in the video)

Gotcha: min_periods makes leading NaN. df.expanding(3).sum() → NaN, NaN, 39.5, …; df.expanding(1).sum() → 12.0, 26.5, 39.5, ….

Try it yourself: https://matrixview-puce.vercel.app/pandas/transform/expanding_sum?tab=animate

df.expanding(min_periods=1).sum()

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas expanding, expanding sum, running total, rolling vs expanding, min_periods, window functions, time series, DataFrame, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: df.temp is 12, 14.5, 13, 17.5, 16, 19, 18.5. What is the last row of df.expanding().sum()? A) 18.5  B) 37.5  C) 92.0  D) 110.5 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/expanding_sum.jpg
- Video: frontend/public/reels/pandas/expanding_sum.mp4


---

# pandas: explode

## Title (pick one; first = recommended)

1. pandas explode in 60 seconds: one row per list item #Shorts  (recommended)
2. pandas explode visualized: lists become rows #Shorts
3. pandas explode: empty lists and repeated labels #Shorts

## Description

```
How df.explode works: every element of a list cell gets its own row, with the other columns copied, and an empty list keeps one row with NaN. The exploded rows keep their original index labels, so pass ignore_index=True for a fresh 0 to n index.

Quiz: Tag lists have lengths 1, 2, 3 and 0. How many rows does df.explode('tags') have?
A) 4  B) 6  C) 3  D) 7
(answer in the video)

Gotcha: Index labels repeat. out.loc[2] → 3 rows, all labelled 2; ignore_index=True → fresh labels 0 to 6.

Try it yourself: https://matrixview-puce.vercel.app/pandas/reshape/explode?tab=animate

df.explode('tags', ignore_index=False)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas explode, list column, explode, ignore_index, NaN, pandas index, DataFrame, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: Tag lists have lengths 1, 2, 3 and 0. How many rows does df.explode('tags') have? A) 4  B) 6  C) 3  D) 7 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/explode.jpg
- Video: frontend/public/reels/pandas/explode.mp4


---

# pandas: ffill

## Title (pick one; first = recommended)

1. pandas ffill in 60 seconds: why the first gap stays NaN #Shorts  (recommended)
2. pandas forward fill visualized #Shorts
3. pandas 3: fillna(method='ffill') is gone, use ffill #Shorts

## Description

```
How df.ffill works: each missing cell takes the last valid value above it in the same column, so the shape never changes. A gap in the first row has nothing above it and stays NaN. In pandas 3, fillna(method='ffill') raises; call ffill directly.

Quiz: humid starts NaN, 68, 66, NaN. After df.ffill(), what is humid on 2026-04-01?
A) NaN  B) 68.0  C) 0.0  D) 63.0
(answer in the video)

Gotcha: fillna(method=) is gone. df.fillna(method='ffill') → TypeError: no keyword 'method'; df.ffill() → the same fill, the modern way.

Try it yourself: https://matrixview-puce.vercel.app/pandas/clean/ffill?tab=animate

df.ffill(limit=None)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas ffill, forward fill, missing values, NaN, fillna, time series, DataFrame, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: humid starts NaN, 68, 66, NaN. After df.ffill(), what is humid on 2026-04-01? A) NaN  B) 68.0  C) 0.0  D) 63.0 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/ffill.jpg
- Video: frontend/public/reels/pandas/ffill.mp4


---

# pandas: fillna

## Title (pick one; first = recommended)

1. pandas fillna in 60 seconds: fill the holes, keep the shape #Shorts  (recommended)
2. pandas fillna vs dropna visualized #Shorts
3. Why NaN turns pandas ints into floats #Shorts

## Description

```
How df.fillna works: every missing cell (NaN, None, NaT) is replaced by the value you pass, and every other cell is copied unchanged, so the shape stays the same. A missing value had already made an integer column float; cast it back with astype after filling.

Quiz: df is (6, 5) with two NaN cells. What is df.fillna(0.0).shape?
A) (4, 5)  B) (6, 4)  C) (5, 5)  D) (6, 5)
(answer in the video)

Gotcha: NaN makes ints into floats. df.fillna(0)['units'] → float64: still floats; .astype({'units': int}) → units is int64 again.

Try it yourself: https://matrixview-puce.vercel.app/pandas/clean/fillna?tab=animate

df.fillna(0.0)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas fillna, missing values, NaN, dropna, astype, clean data, DataFrame, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: df is (6, 5) with two NaN cells. What is df.fillna(0.0).shape? A) (4, 5)  B) (6, 4)  C) (5, 5)  D) (6, 5) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/fillna.jpg
- Video: frontend/public/reels/pandas/fillna.mp4


---

# pandas: filter_rows

## Title (pick one; first = recommended)

1. Filter pandas rows in 60 seconds: boolean masks #Shorts  (recommended)
2. pandas boolean indexing visualized: which rows stay? #Shorts
3. pandas filtering: use & not and #Shorts

## Description

```
How df[condition] works: the condition is tested on every row, giving a True/False mask, and only the True rows are kept, with their original index labels. Columns are untouched. Combine conditions with & and parentheses, not Python's and.

Quiz: df has labels 0 to 5 and units 3, 5, 2, 7, 4, 1. What labels does df[df['units'] › 3] have?
A) [0, 1, 2]  B) [1, 3, 4]  C) [1, 2, 3]  D) [3, 4, 5]
(answer in the video)

Gotcha: Use &, not and. df[a › 3 and b ‹ 4] → ValueError: truth value is ambiguous; df[(a › 3) & (b ‹ 4)] → works: one mask, row by row.

Try it yourself: https://matrixview-puce.vercel.app/pandas/select/filter_rows?tab=animate

df[df['units'] › 3.0]

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas filter, boolean indexing, boolean mask, pandas where rows, filter DataFrame, index labels, DataFrame, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: df has labels 0 to 5 and units 3, 5, 2, 7, 4, 1. What labels does df[df['units'] › 3] have? A) [0, 1, 2]  B) [1, 3, 4]  C) [1, 2, 3]  D) [3, 4, 5] Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/filter_rows.jpg
- Video: frontend/public/reels/pandas/filter_rows.mp4


---

# pandas: from_dict

## Title (pick one; first = recommended)

1. pandas from_dict in 60 seconds: dict to DataFrame #Shorts  (recommended)
2. pd.DataFrame.from_dict visualized #Shorts
3. pandas from_dict: why scalars raise ValueError #Shorts

## Description

```
How pd.DataFrame.from_dict works: each key becomes a column header and each list becomes that column's values, with rows labelled 0, 1, 2. A dict of plain scalars raises a ValueError; wrap the values in lists.

Quiz: Three keys, each a list of 3 values. What is pd.DataFrame.from_dict(d).shape?
A) (3, 1)  B) (3, 3)  C) (1, 3)  D) (9, 1)
(answer in the video)

Gotcha: Scalars need a list (or an index). from_dict(dict(a=1, b=2)) → ValueError: all scalar values; from_dict(dict(a=[1], b=[2])) → works: one row.

Try it yourself: https://matrixview-puce.vercel.app/pandas/create-inspect/from_dict?tab=animate

pd.DataFrame.from_dict(dict(city=['Paris', 'Tokyo', 'Lima'], units=[3, 5, 7], price=[2.5, 4.0, 6.0]), orient='columns')

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas from_dict, dict to DataFrame, create DataFrame, orient, ValueError, pandas basics, DataFrame, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: Three keys, each a list of 3 values. What is pd.DataFrame.from_dict(d).shape? A) (3, 1)  B) (3, 3)  C) (1, 3)  D) (9, 1) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/from_dict.jpg
- Video: frontend/public/reels/pandas/from_dict.mp4


---

# pandas: get_dummies

## Title (pick one; first = recommended)

1. pandas get_dummies in 60 seconds: one-hot encoding visualized #Shorts  (recommended)
2. pd.get_dummies: how many columns come out? #Shorts
3. pandas get_dummies gives True/False, not 0/1 #Shorts

## Description

```
How pd.get_dummies works: a category column is replaced by one new column per distinct value, with a 1 in the row's own category. The rows never change; the column count grows. By default the dummies are True/False; pass dtype=int for 0 and 1.

Quiz: df has 5 columns; city is Paris, Tokyo or Lima. How many columns does pd.get_dummies(df, columns=['city']) have?
A) 5  B) 8  C) 7  D) 3
(answer in the video)

Gotcha: Default dummies are bool. get_dummies(df, columns=['city']) → city_Paris is bool: True/False; dtype='int' → 0s and 1s instead.

Try it yourself: https://matrixview-puce.vercel.app/pandas/reshape/get_dummies?tab=animate

pd.get_dummies(df, columns=['city'], dtype='int', drop_first=False)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas get_dummies, one-hot encoding, dummy variables, categorical data, feature engineering, machine learning, DataFrame, data analysis, pandas, Python, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: df has 5 columns; city is Paris, Tokyo or Lima. How many columns does pd.get_dummies(df, columns=['city']) have? A) 5  B) 8  C) 7  D) 3 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/get_dummies.jpg
- Video: frontend/public/reels/pandas/get_dummies.mp4


---

# pandas: groupby_agg

## Title (pick one; first = recommended)

1. pandas groupby in 60 seconds: split, apply, combine #Shorts  (recommended)
2. How many rows does groupby return? pandas visualized #Shorts
3. pandas groupby drops NaN keys (dropna=False) #Shorts

## Description

```
How df.groupby works: rows with the same key form a group, each group's values are aggregated (here summed), and the result has one row per distinct key, sorted. Six sales in three cities give three rows. Rows with a missing key are dropped unless you pass dropna=False.

Quiz: 6 sales rows, 3 cities. How many rows does df.groupby('city')['units'].sum() return?
A) 6  B) 3  C) 1  D) 5
(answer in the video)

Gotcha: Missing keys are dropped. df.groupby('city').sum() → a NaN city disappears; df.groupby('city', dropna=False) → NaN gets its own group.

Try it yourself: https://matrixview-puce.vercel.app/pandas/aggregate/groupby_agg?tab=animate

df.groupby('city')['units'].agg('sum')

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas groupby, groupby, split apply combine, pandas agg, pandas sum, dropna, DataFrame, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: 6 sales rows, 3 cities. How many rows does df.groupby('city')['units'].sum() return? A) 6  B) 3  C) 1  D) 5 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/groupby_agg.jpg
- Video: frontend/public/reels/pandas/groupby_agg.mp4


---

# pandas: groupby_multi

## Title (pick one; first = recommended)

1. pandas groupby two columns in 60 seconds #Shorts  (recommended)
2. pandas groupby multiple columns + named agg, visualized #Shorts
3. pandas groupby MultiIndex: use reset_index #Shorts

## Description

```
How grouping by two columns works: each distinct (city, product) pair becomes one group, and named aggregation sums units and averages price per group. Ten rows give nine pairs. The keys end up in a MultiIndex, so use reset_index to turn them back into columns.

Quiz: 10 rows, 3 cities × 3 products. How many rows does df.groupby(['city', 'product']).agg(...) give?
A) 10  B) 3  C) 6  D) 9
(answer in the video)

Gotcha: Keys move into the index. out['city'] → KeyError: city is in the index; out.reset_index() → city, product are columns again.

Try it yourself: https://matrixview-puce.vercel.app/pandas/aggregate/groupby_multi?tab=animate

df.groupby(['city', 'product']).agg(units=('units', 'sum'), price=('price', 'mean'))

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas groupby, multiple columns, named aggregation, MultiIndex, reset_index, pandas agg, DataFrame, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: 10 rows, 3 cities × 3 products. How many rows does df.groupby(['city', 'product']).agg(...) give? A) 10  B) 3  C) 6  D) 9 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/groupby_multi.jpg
- Video: frontend/public/reels/pandas/groupby_multi.mp4


---

# pandas: groupby_size

## Title (pick one; first = recommended)

1. pandas groupby size in 60 seconds: rows per group #Shorts  (recommended)
2. pandas groupby size vs count, visualized #Shorts
3. Count rows per category in pandas #Shorts

## Description

```
How groupby size works: rows are sorted into buckets by key and each bucket reports how many rows it holds, so six sales become Lima 1, Paris 3, Tokyo 2. size counts every row; count skips missing values and returns one column per field.

Quiz: What is df.groupby('city').size()['Paris']?
A) 3  B) 1  C) 2  D) 6
(answer in the video)

Gotcha: size counts rows; count skips NaN. g.size() → Series: every row; g.count() → DataFrame: non-missing cells.

Try it yourself: https://matrixview-puce.vercel.app/pandas/aggregate/groupby_size?tab=animate

df.groupby('city').size()

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas groupby, groupby size, pandas count, value counts, missing values, DataFrame, python pandas, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: What is df.groupby('city').size()['Paris']? A) 3  B) 1  C) 2  D) 6 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/groupby_size.jpg
- Video: frontend/public/reels/pandas/groupby_size.mp4


---

# pandas: groupby_transform

## Title (pick one; first = recommended)

1. pandas groupby transform in 60 seconds #Shorts  (recommended)
2. pandas transform vs agg, visualized #Shorts
3. Add a group average column in pandas #Shorts

## Description

```
How groupby transform works: each group's result is computed once and copied back to every row of that group, so six rows stay six. Paris rows all get 2.0. Using agg instead returns one row per city, which does not line up when assigned as a column.

Quiz: 6 rows, 3 cities. How long is df.groupby('city')['units'].transform('mean')?
A) 6  B) 3  C) 4  D) 1
(answer in the video)

Gotcha: agg collapses; transform keeps rows. df['avg'] = g.agg('mean') → all NaN: the index is city; df['avg'] = g.transform('mean') → lines up row by row.

Try it yourself: https://matrixview-puce.vercel.app/pandas/aggregate/groupby_transform?tab=animate

df.groupby('city')['units'].transform('mean')

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas transform, groupby transform, pandas groupby, pandas agg, group mean, feature engineering, DataFrame, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: 6 rows, 3 cities. How long is df.groupby('city')['units'].transform('mean')? A) 6  B) 3  C) 4  D) 1 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/groupby_transform.jpg
- Video: frontend/public/reels/pandas/groupby_transform.mp4


---

# pandas: head

## Title (pick one; first = recommended)

1. pandas head in 60 seconds: what shape comes back? #Shorts  (recommended)
2. pandas head vs nlargest, visualized #Shorts
3. df.head(3) is not the top 3 rows #Shorts

## Description

```
How df.head(n) works: the first n rows are copied whole, with their index labels, and every column is kept. Six rows by five columns become three by five. head follows the current order, so use nlargest for the biggest values.

Quiz: df is (6, 5). What is df.head(3).shape?
A) (3, 5)  B) (6, 3)  C) (3, 3)  D) (5, 3)
(answer in the video)

Gotcha: head is first rows, not top rows. df.head(3)['units'] → 3, 5, 2: just the first rows; df.nlargest(3, 'units') → 7, 5, 4: the biggest units.

Try it yourself: https://matrixview-puce.vercel.app/pandas/create-inspect/head?tab=animate

df.head(3)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas head, head, nlargest, DataFrame, pandas basics, python pandas, data analysis, pandas tutorial, pandas, Python, machine learning, MatrixView, visualization
```

## Pinned comment

```
Quiz time: df is (6, 5). What is df.head(3).shape? A) (3, 5)  B) (6, 3)  C) (3, 3)  D) (5, 3) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/head.jpg
- Video: frontend/public/reels/pandas/head.mp4


---

# pandas: iloc

## Title (pick one; first = recommended)

1. pandas iloc in 60 seconds: slice by position #Shorts  (recommended)
2. pandas .iloc visualized: what shape comes out? #Shorts
3. pandas iloc slices exclude the end, loc includes it #Shorts

## Description

```
How df.iloc works: rows and columns are picked by integer position, and the cells where they cross are returned with their labels. Slices work like Python's: the stop is excluded. iloc rejects column names; use positions or loc.

Quiz: df is (6, 5). What is df.iloc[1:4, 1:4].shape?
A) (3, 3)  B) (4, 4)  C) (3, 4)  D) (4, 3)
(answer in the video)

Gotcha: iloc rejects names. df.iloc[1:4, 'city'] → ValueError: positions only; df.iloc[1:4, 1] → city: column position 1.

Try it yourself: https://matrixview-puce.vercel.app/pandas/select/iloc?tab=animate

df.iloc[1:4, 1:4]

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas iloc, loc vs iloc, position indexing, slice DataFrame, select rows, python slicing, DataFrame, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: df is (6, 5). What is df.iloc[1:4, 1:4].shape? A) (3, 3)  B) (4, 4)  C) (3, 4)  D) (4, 3) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/iloc.jpg
- Video: frontend/public/reels/pandas/iloc.mp4


---

# pandas: interpolate

## Title (pick one; first = recommended)

1. pandas interpolate in 60 seconds: fill gaps with a line #Shorts  (recommended)
2. pandas interpolate visualized: linear vs time #Shorts
3. pandas interpolate ignores your dates (unless you ask) #Shorts

## Description

```
How df.interpolate works: each gap is filled on a straight line between the valid values around it, and every other cell is copied unchanged. Linear treats rows as equally spaced; method='time' uses the real dates in a DatetimeIndex.

Quiz: temp is 12, NaN, NaN, 15. After df.interpolate(), what is temp on 2026-04-02?
A) 12.0  B) 13.5  C) 15.0  D) 13.0
(answer in the video)

Gotcha: linear ignores the dates. df.interpolate() → 13.0: rows equally spaced; df.interpolate(method='time') → 12.75: uses the real dates.

Try it yourself: https://matrixview-puce.vercel.app/pandas/clean/interpolate?tab=animate

df.interpolate(method='linear', limit_direction='forward')

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas interpolate, missing values, linear interpolation, time series, NaN, DatetimeIndex, DataFrame, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: temp is 12, NaN, NaN, 15. After df.interpolate(), what is temp on 2026-04-02? A) 12.0  B) 13.5  C) 15.0  D) 13.0 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/interpolate.jpg
- Video: frontend/public/reels/pandas/interpolate.mp4


---

# pandas: isin

## Title (pick one; first = recommended)

1. pandas isin in 60 seconds: filter by a list of values #Shorts  (recommended)
2. pandas isin visualized: how many rows stay? #Shorts
3. pandas isin needs a list, not a string #Shorts

## Description

```
How Series.isin works: each value is checked against a list, giving a True/False mask; indexing the DataFrame with it keeps only the matching rows, with their labels. Pass a list even for one value; a bare string raises TypeError.

Quiz: df has 10 rows: 4 Paris, 3 Tokyo, 3 Lima. How many rows does df[df['city'].isin(['Paris', 'Lima'])] have?
A) 4  B) 3  C) 6  D) 7
(answer in the video)

Gotcha: isin needs a list. df.city.isin('Paris') → TypeError: only list-like; df.city.isin(['Paris']) → works: a one-item list.

Try it yourself: https://matrixview-puce.vercel.app/pandas/select/isin?tab=animate

df[df['city'].isin(['Paris', 'Lima'])]

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas isin, filter rows, boolean mask, SQL IN, pandas filtering, TypeError, DataFrame, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: df has 10 rows: 4 Paris, 3 Tokyo, 3 Lima. How many rows does df[df['city'].isin(['Paris', 'Lima'])] have? A) 4  B) 3  C) 6  D) 7 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/isin.jpg
- Video: frontend/public/reels/pandas/isin.mp4


---

# pandas: isna

## Title (pick one; first = recommended)

1. pandas isna in 60 seconds: find missing values #Shorts  (recommended)
2. pandas isna visualized: a mask of missing cells #Shorts
3. Why == np.nan never works in pandas #Shorts

## Description

```
How df.isna works: every cell is replaced by True if it is missing and False otherwise, so the shape stays the same. Here six by five with four True cells. Comparing with == np.nan never finds anything, because NaN is not equal to itself.

Quiz: How many True cells are in df.isna()?
A) 2  B) 3  C) 30  D) 4
(answer in the video)

Gotcha: == np.nan is always False. df['units'] == np.nan → all False, even the holes; df['units'].isna() → True in rows 2 and 5.

Try it yourself: https://matrixview-puce.vercel.app/pandas/clean/isna?tab=animate

df.isna()

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas isna, isnull, missing values, NaN, boolean mask, data cleaning, DataFrame, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: How many True cells are in df.isna()? A) 2  B) 3  C) 30  D) 4 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/isna.jpg
- Video: frontend/public/reels/pandas/isna.mp4


---

# pandas: join

## Title (pick one; first = recommended)

1. pandas join in 60 seconds: how many rows? #Shorts  (recommended)
2. pandas join visualized: left join on the index #Shorts
3. pandas join: columns overlap error explained #Shorts

## Description

```
How df.join works: rows are matched on the index, and a left join keeps every left row; unmatched ones get NaN, and right rows with no partner are dropped. Shared column names raise a ValueError unless you pass suffixes.

Quiz: people has ids 1–4, contacts has 2, 3, 5. How many rows does people.join(contacts, how='left') have?
A) 2  B) 5  C) 4  D) 3
(answer in the video)

Gotcha: Overlapping names raise. people.join(people) → ValueError: columns overlap; suffixes=('', '_r') → name_r, city_r, age_r.

Try it yourself: https://matrixview-puce.vercel.app/pandas/combine/join?tab=animate

people.join(contacts, how='left')

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas join, left join, join on index, merge, suffixes, NaN, DataFrame, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: people has ids 1–4, contacts has 2, 3, 5. How many rows does people.join(contacts, how='left') have? A) 2  B) 5  C) 4  D) 3 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/join.jpg
- Video: frontend/public/reels/pandas/join.mp4


---

# pandas: loc

## Title (pick one; first = recommended)

1. pandas loc in 60 seconds: label slices include the end #Shorts  (recommended)
2. pandas .loc visualized: rows by label, columns by name #Shorts
3. pandas loc vs iloc: why loc[0] fails #Shorts

## Description

```
How df.loc works: rows are picked by index label and columns by name, and only the cells where they cross are returned. A label slice like 'Ben':'Dev' includes both ends. loc[0] looks for the label 0, not the first row; use iloc for positions.

Quiz: df is indexed Ana, Ben, Chen, Dev. How many rows does df.loc['Ben':'Dev', ['city', 'age']] have?
A) 1  B) 2  C) 4  D) 3
(answer in the video)

Gotcha: loc takes labels, not positions. df.loc[0] → KeyError: 0 is not a label; df.iloc[0] → Ana's row: position 0.

Try it yourself: https://matrixview-puce.vercel.app/pandas/select/loc?tab=animate

df.loc['Ben':'Dev', ['city', 'age']]

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas loc, loc vs iloc, label indexing, select rows, slice DataFrame, index labels, DataFrame, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: df is indexed Ana, Ben, Chen, Dev. How many rows does df.loc['Ben':'Dev', ['city', 'age']] have? A) 1  B) 2  C) 4  D) 3 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/loc.jpg
- Video: frontend/public/reels/pandas/loc.mp4


---

# pandas: map

## Title (pick one; first = recommended)

1. pandas map in 60 seconds: why you get NaN #Shorts  (recommended)
2. pandas map vs replace, visualized #Shorts
3. pandas Series.map with a dict: missing keys become NaN #Shorts

## Description

```
How Series.map works with a dictionary: each value is looked up and replaced by its match, keeping the same index and length. A value with no key becomes NaN, so Lima turns into NaN here. Use replace to leave unmatched values unchanged.

Quiz: s is Paris, Tokyo, Paris, Lima. With s.map(dict(Paris='France', Tokyo='Japan')), what does Lima become?
A) 'Lima'  B) 'Peru'  C) NaN  D) KeyError
(answer in the video)

Gotcha: Missing keys become NaN. s.map(d) → Lima → NaN; s.replace(d) → Lima stays Lima.

Try it yourself: https://matrixview-puce.vercel.app/pandas/transform/map?tab=animate

s.map(dict(Paris='France', Tokyo='Japan'))

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas map, Series.map, dictionary mapping, pandas replace, NaN, recode values, pandas tutorial, data cleaning, pandas, DataFrame, Python, machine learning, MatrixView, visualization
```

## Pinned comment

```
Quiz time: s is Paris, Tokyo, Paris, Lima. With s.map(dict(Paris='France', Tokyo='Japan')), what does Lima become? A) 'Lima'  B) 'Peru'  C) NaN  D) KeyError Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/map.jpg
- Video: frontend/public/reels/pandas/map.mp4


---

# pandas: mask

## Title (pick one; first = recommended)

1. pandas mask in 60 seconds: hide what's True #Shorts  (recommended)
2. pandas df.mask visualized: is 80 greater than 80? #Shorts
3. pandas mask turns ints into floats #Shorts

## Description

```
How DataFrame.mask works: each cell is tested by the condition; cells where it is True become NaN and the rest are copied unchanged. The shape never changes. The NaN makes integer columns float; pass a replacement value to keep integers.

Quiz: Ben's chem score is 80. What is df.mask(df › 80).loc['Ben', 'chem']?
A) NaN  B) 0.0  C) 80.0  D) True
(answer in the video)

Gotcha: NaN turns ints into floats. df.mask(df › 80) → float64: 72 shows as 72.0; df.mask(df › 80, 0) → int64: hidden scores become 0.

Try it yourself: https://matrixview-puce.vercel.app/pandas/select/mask?tab=animate

df.mask(df › 80)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas mask, pandas where, conditional replace, NaN, boolean mask, data cleaning, DataFrame, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: Ben's chem score is 80. What is df.mask(df › 80).loc['Ben', 'chem']? A) NaN  B) 0.0  C) 80.0  D) True Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/mask.jpg
- Video: frontend/public/reels/pandas/mask.mp4


---

# pandas: mean

## Title (pick one; first = recommended)

1. pandas mean in 60 seconds: average every column #Shorts  (recommended)
2. pandas df.mean() visualized, step by step #Shorts
3. pandas mean TypeError on text? Use numeric_only #Shorts

## Description

```
How df.mean works: each column's values are added and divided by how many there are, so four students' scores become one average per subject, as floats. If the table has text columns, mean raises a TypeError; pass numeric_only=True.

Quiz: Math scores 90, 72, 85, 64. What is df.mean()['math']?
A) 311  B) 78.5  C) 77  D) 77.75
(answer in the video)

Gotcha: Text columns make mean raise. mixed.mean() → TypeError: string column; mixed.mean(numeric_only=True) → averages the numbers only.

Try it yourself: https://matrixview-puce.vercel.app/pandas/aggregate/mean?tab=animate

df.mean(axis='index')

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas mean, average, numeric_only, aggregation, TypeError, DataFrame, python pandas, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: Math scores 90, 72, 85, 64. What is df.mean()['math']? A) 311  B) 78.5  C) 77  D) 77.75 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/mean.jpg
- Video: frontend/public/reels/pandas/mean.mp4


---

# pandas: median

## Title (pick one; first = recommended)

1. pandas median in 60 seconds: the middle of four values #Shorts  (recommended)
2. pandas median vs mean, visualized #Shorts
3. Why pandas median returns a value not in your data #Shorts

## Description

```
How df.median works: each column is sorted and the middle value kept; with an even count, the two middle values are averaged. Math scores 64, 72, 85, 90 give 78.5, which no student scored. Use quantile with interpolation='lower' for a real value.

Quiz: Math scores 90, 72, 85, 64. What is df.median()['math']?
A) 85  B) 77.75  C) 78.5  D) 72
(answer in the video)

Gotcha: Even count → average of two middles. df['math'].median() → 78.5: nobody scored that; quantile(.5,interpolation='lower') → 72: a real score.

Try it yourself: https://matrixview-puce.vercel.app/pandas/aggregate/median?tab=animate

df.median(axis='index')

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas median, median, quantile, statistics, aggregation, DataFrame, python pandas, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: Math scores 90, 72, 85, 64. What is df.median()['math']? A) 85  B) 77.75  C) 78.5  D) 72 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/median.jpg
- Video: frontend/public/reels/pandas/median.mp4


---

# pandas: melt

## Title (pick one; first = recommended)

1. pandas melt in 60 seconds: wide to long #Shorts  (recommended)
2. pandas melt visualized: 4×4 becomes 12×3 #Shorts
3. pandas melt: why you need id_vars #Shorts

## Description

```
How df.melt works: every value column becomes a block of rows, with the id columns copied and the old column name written into a new column. A (4, 4) score table melts into (12, 3), one row per (name, subject). Without id_vars the name column is melted too.

Quiz: df has 4 rows: name, math, physics, chem. How many rows does df.melt(id_vars='name') have?
A) 12  B) 4  C) 16  D) 3
(answer in the video)

Gotcha: Forget id_vars, lose the names. df.melt() → (16, 2): name melted like a score; df.melt(id_vars='name') → (12, 3): one row per (name, subject).

Try it yourself: https://matrixview-puce.vercel.app/pandas/reshape/melt?tab=animate

df.melt(id_vars='name', var_name='subject', value_name='score')

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas melt, wide to long, unpivot, id_vars, reshape data, tidy data, DataFrame, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: df has 4 rows: name, math, physics, chem. How many rows does df.melt(id_vars='name') have? A) 12  B) 4  C) 16  D) 3 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/melt.jpg
- Video: frontend/public/reels/pandas/melt.mp4


---

# pandas: merge

## Title (pick one; first = recommended)

1. pandas merge in 60 seconds: why Ben appears twice #Shorts  (recommended)
2. pd.merge visualized: inner join row by row #Shorts
3. pandas merge: duplicate keys multiply rows #Shorts

## Description

```
How pd.merge works: rows whose key columns are equal pair up, and each pair becomes one output row. A key that repeats on one side repeats its partner too, and an inner join drops rows with no match. Use validate='one_to_one' to catch unexpected duplicates.

Quiz: Ben has 2 orders, Chen has 0, Ana and Dev 1 each. How many rows does pd.merge(left, right, on='id') give?
A) 5  B) 3  C) 4  D) 6
(answer in the video)

Gotcha: Duplicate keys multiply rows. pd.merge(left, right, on='id') → Ben's 2 orders → 2 Ben rows; validate='one_to_one' → MergeError: keys not unique in right.

Try it yourself: https://matrixview-puce.vercel.app/pandas/combine/merge?tab=animate

pd.merge(left, right, on='id', how='inner')

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas merge, pd.merge, inner join, join DataFrames, SQL join, validate, DataFrame, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: Ben has 2 orders, Chen has 0, Ana and Dev 1 each. How many rows does pd.merge(left, right, on='id') give? A) 5  B) 3  C) 4  D) 6 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/merge.jpg
- Video: frontend/public/reels/pandas/merge.mp4


---

# pandas: merge_left_right_on

## Title (pick one; first = recommended)

1. pandas merge left_on right_on in 60 seconds #Shorts  (recommended)
2. pd.merge with different key names visualized #Shorts
3. pandas merge: why you get two key columns #Shorts

## Description

```
How pd.merge with left_on and right_on works: rows pair up when the two key columns are equal, even though they have different names. Both key columns stay in the result. Keys must share a dtype, or pandas raises a ValueError.

Quiz: people has 4 columns, cities has 2. How many columns does pd.merge(people, cities, left_on='city', right_on='town') have?
A) 6  B) 5  C) 4  D) 7
(answer in the video)

Gotcha: Key dtypes must match. left_on='id', right_on='town' → ValueError: int64 vs str keys; .astype(str) → cast keys to one dtype first.

Try it yourself: https://matrixview-puce.vercel.app/pandas/combine/merge_left_right_on?tab=animate

pd.merge(people, cities, left_on='city', right_on='town', how='inner')

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas merge, left_on, right_on, inner join, pd.merge, join keys, DataFrame, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: people has 4 columns, cities has 2. How many columns does pd.merge(people, cities, left_on='city', right_on='town') have? A) 6  B) 5  C) 4  D) 7 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/merge_left_right_on.jpg
- Video: frontend/public/reels/pandas/merge_left_right_on.mp4


---

# pandas: nlargest

## Title (pick one; first = recommended)

1. pandas nlargest in 60 seconds: top n rows #Shorts  (recommended)
2. pandas nlargest visualized: which labels come back? #Shorts
3. pandas nlargest drops ties silently #Shorts

## Description

```
How df.nlargest works: the n rows with the biggest values in a column are returned, largest first, each whole row with its original label. With ties at the cut, keep='first' drops some silently; keep='all' returns every tied row.

Quiz: df has labels 0 to 5 and units 3, 5, 2, 7, 4, 1. What is list(df.nlargest(3, 'units').index)?
A) [3, 1, 4]  B) [1, 3, 4]  C) [0, 1, 2]  D) [4, 1, 3]
(answer in the video)

Gotcha: Ties get cut silently. df.nlargest(2, 'price') → rows 5, 1: row 2 ties, cut; keep='all' → rows 5, 1, 2: 3 rows for n=2.

Try it yourself: https://matrixview-puce.vercel.app/pandas/select/nlargest?tab=animate

df.nlargest(3, 'units', keep='first')

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas nlargest, top n rows, sort_values, ties, ranking, index labels, DataFrame, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: df has labels 0 to 5 and units 3, 5, 2, 7, 4, 1. What is list(df.nlargest(3, 'units').index)? A) [3, 1, 4]  B) [1, 3, 4]  C) [0, 1, 2]  D) [4, 1, 3] Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/nlargest.jpg
- Video: frontend/public/reels/pandas/nlargest.mp4


---

# pandas: notna

## Title (pick one; first = recommended)

1. pandas notna in 60 seconds: a mask of real values #Shorts  (recommended)
2. pandas notna vs isna, visualized #Shorts
3. pandas notna: empty strings are not missing #Shorts

## Description

```
How df.notna works: every cell becomes True if it has a value and False if it is missing, so a six by five table gives a six by five mask, the opposite of isna. Empty strings count as values; replace them with NaN first if they are gaps.

Quiz: df is (6, 5) with 4 NaN cells. What is df.notna().shape?
A) (6, 5)  B) (2, 5)  C) (6,)  D) (4, 5)
(answer in the video)

Gotcha: '' counts as a value. pd.Series(['', None]).notna() → True, False: '' is a value; .replace('', np.nan).notna() → False, False.

Try it yourself: https://matrixview-puce.vercel.app/pandas/clean/notna?tab=animate

df.notna()

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas notna, notnull, isna, missing values, boolean mask, data cleaning, DataFrame, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: df is (6, 5) with 4 NaN cells. What is df.notna().shape? A) (6, 5)  B) (2, 5)  C) (6,)  D) (4, 5) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/notna.jpg
- Video: frontend/public/reels/pandas/notna.mp4


---

# pandas: nsmallest

## Title (pick one; first = recommended)

1. pandas nsmallest in 60 seconds: bottom n rows #Shorts  (recommended)
2. pandas nsmallest visualized: which labels come back? #Shorts
3. pandas nsmallest fails on text columns #Shorts

## Description

```
How df.nsmallest works: the n rows with the smallest values in a column are returned, smallest first, each whole row with its original label. It needs a numeric or date column; for text, use sort_values then head.

Quiz: df has labels 0 to 5 and units 3, 5, 2, 7, 4, 1. What is list(df.nsmallest(3, 'units').index)?
A) [0, 1, 2]  B) [5, 2, 0]  C) [0, 2, 5]  D) [5, 3, 1]
(answer in the video)

Gotcha: Numbers only, not text. df.nsmallest(2, 'city') → TypeError: dtype str; df.sort_values('city').head(2) → works for text.

Try it yourself: https://matrixview-puce.vercel.app/pandas/select/nsmallest?tab=animate

df.nsmallest(3, 'units', keep='first')

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas nsmallest, bottom n rows, sort_values, head, ranking, index labels, DataFrame, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: df has labels 0 to 5 and units 3, 5, 2, 7, 4, 1. What is list(df.nsmallest(3, 'units').index)? A) [0, 1, 2]  B) [5, 2, 0]  C) [0, 2, 5]  D) [5, 3, 1] Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/nsmallest.jpg
- Video: frontend/public/reels/pandas/nsmallest.mp4


---

# pandas: nunique

## Title (pick one; first = recommended)

1. pandas nunique in 60 seconds: NaN doesn't count #Shorts  (recommended)
2. pandas nunique visualized: one count per column #Shorts
3. pandas nunique vs len(unique()) #Shorts

## Description

```
How df.nunique works: each column collapses to the number of distinct values in it, so a 6 by 5 table gives five counts. Missing values are skipped by default, which is why len(unique()) can be one larger.

Quiz: units is 3, 5, NaN, 7, 4, 1. What is df.nunique()['units']?
A) 6  B) 4  C) 5  D) 1
(answer in the video)

Gotcha: len(unique()) counts NaN. len(df['units'].unique()) → 6: NaN is included; df['units'].nunique() → 5: NaN is skipped.

Try it yourself: https://matrixview-puce.vercel.app/pandas/create-inspect/nunique?tab=animate

df.nunique(dropna=True)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas nunique, unique values, pandas unique, distinct count, NaN, dropna, DataFrame, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: units is 3, 5, NaN, 7, 4, 1. What is df.nunique()['units']? A) 6  B) 4  C) 5  D) 1 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/nunique.jpg
- Video: frontend/public/reels/pandas/nunique.mp4


---

# pandas: pct_change

## Title (pick one; first = recommended)

1. pandas pct_change in 60 seconds: fraction, not percent #Shorts  (recommended)
2. pandas pct_change visualized: day-over-day growth #Shorts
3. pandas 3 pct_change no longer fills gaps #Shorts

## Description

```
How df.pct_change works: each row is its value divided by the previous row's value, minus one, so 12 to 14.5 gives 0.2083 (a fraction; multiply by 100 for percent). The first row is NaN. Since pandas 3 missing values are not forward-filled first, so call ffill yourself if you need that.

Quiz: df.temp starts 12.0, 14.5, … What is the March 2 row of df.pct_change()?
A) 2.5  B) 20.83  C) 0.2083  D) 1.2083
(answer in the video)

Gotcha: Gaps are not filled any more. s.pct_change() → 10, NaN, 12 → NaN, NaN, NaN; s.ffill().pct_change() → NaN, 0.0, 0.2.

Try it yourself: https://matrixview-puce.vercel.app/pandas/transform/pct_change?tab=animate

df.pct_change(periods=1)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas pct_change, percent change, growth rate, time series, ffill, pandas 3, DataFrame, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: df.temp starts 12.0, 14.5, … What is the March 2 row of df.pct_change()? A) 2.5  B) 20.83  C) 0.2083  D) 1.2083 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/pct_change.jpg
- Video: frontend/public/reels/pandas/pct_change.mp4


---

# pandas: pivot

## Title (pick one; first = recommended)

1. pandas pivot in 60 seconds: long to wide #Shorts  (recommended)
2. pandas pivot visualized: where each value lands #Shorts
3. pandas pivot vs pivot_table: duplicate entries #Shorts

## Description

```
How df.pivot works: values of the index column become rows, values of the columns column become columns, and each value lands in the cell of its two keys. Six long rows become a 2 by 3 table. Duplicate key pairs raise ValueError; pivot_table aggregates them instead.

Quiz: Ben scored chem 80, math 72, physics 68. In df.pivot(index='name', columns='subject', values='score'), what is at (Ben, math)?
A) 72  B) 80  C) 68  D) NaN
(answer in the video)

Gotcha: Duplicate pairs raise. df.pivot(...) → ValueError: duplicate entries; df.pivot_table(..., aggfunc='sum') → duplicates are added up.

Try it yourself: https://matrixview-puce.vercel.app/pandas/reshape/pivot?tab=animate

df.pivot(index='name', columns='subject', values='score')

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas pivot, pivot_table, long to wide, reshape data, ValueError, duplicate entries, DataFrame, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: Ben scored chem 80, math 72, physics 68. In df.pivot(index='name', columns='subject', values='score'), what is at (Ben, math)? A) 72  B) 80  C) 68  D) NaN Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/pivot.jpg
- Video: frontend/public/reels/pandas/pivot.mp4


---

# pandas: pivot_table

## Title (pick one; first = recommended)

1. pandas pivot_table in 60 seconds: where does each value land? #Shorts  (recommended)
2. pandas pivot_table visualized: city × product #Shorts
3. pivot_table's default aggfunc is mean, not sum #Shorts

## Description

```
How df.pivot_table works: one row per value of the index column, one column per value of the columns column, and each cell aggregates the values of the rows with that pair of keys. Pairs with no rows are NaN. The default aggfunc is mean, so pass aggfunc='sum' for totals.

Quiz: Lima only sold tea. In df.pivot_table(index='city', columns='product', values='units', aggfunc='sum'), what is at (Lima, cake)?
A) 0  B) 7  C) an error  D) NaN
(answer in the video)

Gotcha: The default aggfunc is mean. df.pivot_table(...) → no aggfunc: each cell is a mean; aggfunc='sum' → each cell is a total.

Try it yourself: https://matrixview-puce.vercel.app/pandas/reshape/pivot_table?tab=animate

df.pivot_table(index='city', columns='product', values='units', aggfunc='sum')

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas pivot_table, pivot table, pandas pivot, aggfunc, reshape data, NaN, DataFrame, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: Lima only sold tea. In df.pivot_table(index='city', columns='product', values='units', aggfunc='sum'), what is at (Lima, cake)? A) 0  B) 7  C) an error  D) NaN Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/pivot_table.jpg
- Video: frontend/public/reels/pandas/pivot_table.mp4


---

# pandas: query

## Title (pick one; first = recommended)

1. pandas query in 60 seconds: filter with a string #Shorts  (recommended)
2. pandas df.query visualized: how many rows survive? #Shorts
3. pandas query: use @ for Python variables #Shorts

## Description

```
How df.query works: the string is evaluated on every row, giving a True/False mask, and only True rows are kept with their original labels. Inside the string, and/or work and bare names are columns; prefix Python variables with @.

Quiz: df has 10 rows. How many rows does df.query("units ›= 3 and city != 'Lima'") keep?
A) 4  B) 5  C) 7  D) 3
(answer in the video)

Gotcha: Use @ for Python variables. df.query('units ›= n') → UndefinedVariableError: n; df.query('units ›= @n') → uses the variable n.

Try it yourself: https://matrixview-puce.vercel.app/pandas/select/query?tab=animate

df.query("units ›= 3 and city != 'Lima'")

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas query, filter rows, boolean mask, df.query, pandas filtering, index labels, DataFrame, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: df has 10 rows. How many rows does df.query("units ›= 3 and city != 'Lima'") keep? A) 4  B) 5  C) 7  D) 3 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/query.jpg
- Video: frontend/public/reels/pandas/query.mp4


---

# pandas: rank

## Title (pick one; first = recommended)

1. pandas rank in 60 seconds: how ties are ranked #Shorts  (recommended)
2. pandas rank method average vs dense, visualized #Shorts
3. Why pandas rank gives 4.5 #Shorts

## Description

```
How Series.rank works: each value is replaced by its position in sorted order, keeping the same index. With the default method='average', tied values share the mean of the places they cover, so three ties at the bottom all get 2. Use method='dense' or 'min' for whole-number ranks.

Quiz: s is 2.5, 4.0, 4.0, 2.5, 2.5, 6.0. What rank does each 2.5 get from s.rank()?
A) 1  B) 2  C) 1.5  D) 3
(answer in the video)

Gotcha: Ties average, then skip. s.rank() → 2, 4.5, 4.5, 2, 2, 6; s.rank(method='dense') → 1, 2, 2, 1, 1, 3.

Try it yourself: https://matrixview-puce.vercel.app/pandas/transform/rank?tab=animate

s.rank(method='average', ascending=True)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas rank, rank ties, method dense, method average, ranking data, pandas Series, pandas tutorial, data analysis, pandas, DataFrame, Python, machine learning, MatrixView, visualization
```

## Pinned comment

```
Quiz time: s is 2.5, 4.0, 4.0, 2.5, 2.5, 6.0. What rank does each 2.5 get from s.rank()? A) 1  B) 2  C) 1.5  D) 3 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/rank.jpg
- Video: frontend/public/reels/pandas/rank.mp4


---

# pandas: rename_columns

## Title (pick one; first = recommended)

1. pandas rename columns in 60 seconds: where does it go? #Shorts  (recommended)
2. pandas rename visualized: only the header changes #Shorts
3. pandas rename: typos fail silently #Shorts

## Description

```
How df.rename(columns=...) works: each old name in the mapping is swapped for the new one, in place in the column order, and the data is copied unchanged. A name that doesn't exist is silently ignored; pass errors='raise' to catch typos.

Quiz: df has columns date, city, product, units, price. What is out.columns.get_loc('qty')?
A) 0  B) 4  C) 5  D) 3
(answer in the video)

Gotcha: A typo renames nothing, silently. rename(columns={'unit': 'qty'}) → no error, nothing renamed; errors='raise' → KeyError: 'unit' not found.

Try it yourself: https://matrixview-puce.vercel.app/pandas/clean/rename_columns?tab=animate

df.rename(columns=dict(units='qty'))

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas rename, rename columns, column names, errors raise, KeyError, clean data, DataFrame, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: df has columns date, city, product, units, price. What is out.columns.get_loc('qty')? A) 0  B) 4  C) 5  D) 3 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/rename_columns.jpg
- Video: frontend/public/reels/pandas/rename_columns.mp4


---

# pandas: replace

## Title (pick one; first = recommended)

1. pandas replace in 60 seconds: how many cells change? #Shorts  (recommended)
2. pandas replace visualized: whole cells only #Shorts
3. pandas replace vs regex=True #Shorts

## Description

```
How df.replace works: every cell equal to the old value is swapped for the new one, and every other cell is copied unchanged. It matches whole cells; pass regex=True to replace text inside cells.

Quiz: df is (4, 5); city is Paris, Tokyo, Paris, Lima. How many cells does df.replace('Paris', 'Rome') change?
A) 2  B) 1  C) 4  D) 0
(answer in the video)

Gotcha: It matches whole cells only. df.replace('Par', 'X') → no change: whole cells only; regex=True → matches inside: 'Xis'.

Try it yourself: https://matrixview-puce.vercel.app/pandas/clean/replace?tab=animate

df.replace('Paris', 'Rome')

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas replace, replace values, regex, string replace, clean data, find and replace, DataFrame, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: df is (4, 5); city is Paris, Tokyo, Paris, Lima. How many cells does df.replace('Paris', 'Rome') change? A) 2  B) 1  C) 4  D) 0 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/replace.jpg
- Video: frontend/public/reels/pandas/replace.mp4


---

# pandas: resample

## Title (pick one; first = recommended)

1. pandas resample in 60 seconds: daily to 2-day averages #Shorts  (recommended)
2. pandas resample time series, visualized #Shorts
3. pandas resample TypeError? You need a DatetimeIndex #Shorts

## Description

```
How df.resample works: rows are grouped into time bins of the index, here two days each, and every bin collapses to one aggregate. Ten daily temperatures become five two-day averages labelled by each bin's start. resample needs a DatetimeIndex, or pass on= a date column.

Quiz: 10 daily rows. How many rows does df.resample('2D').mean() give?
A) 10  B) 2  C) 5  D) 20
(answer in the video)

Gotcha: resample needs a DatetimeIndex. df.reset_index().resample('2D') → TypeError: no DatetimeIndex; .resample('2D', on='day') → uses the day column.

Try it yourself: https://matrixview-puce.vercel.app/pandas/aggregate/resample?tab=animate

df.resample('2D').agg('mean')

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas resample, time series, DatetimeIndex, downsampling, groupby time, pandas mean, python pandas, data analysis, pandas, DataFrame, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: 10 daily rows. How many rows does df.resample('2D').mean() give? A) 10  B) 2  C) 5  D) 20 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/resample.jpg
- Video: frontend/public/reels/pandas/resample.mp4


---

# pandas: reset_index

## Title (pick one; first = recommended)

1. pandas reset_index in 60 seconds: labels become a column #Shorts  (recommended)
2. pandas reset_index visualized: one MultiIndex level #Shorts
3. pandas reset_index(drop=True) deletes your labels #Shorts

## Description

```
How df.reset_index works: the chosen index level leaves the row labels and is inserted as the first column, so a frame indexed by city and name becomes indexed by city alone. With drop=True the labels are thrown away instead.

Quiz: df is indexed by (city, name) with columns id, age. Which column is first in df.reset_index(level='name')?
A) id  B) city  C) age  D) name
(answer in the video)

Gotcha: drop=True deletes the labels. df.reset_index(drop=True) → city and name are gone; df.reset_index() → both levels become columns.

Try it yourself: https://matrixview-puce.vercel.app/pandas/reshape/reset_index?tab=animate

df.reset_index(level='name', drop=False)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas reset_index, MultiIndex, pandas index, set_index, drop=True, index level, DataFrame, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: df is indexed by (city, name) with columns id, age. Which column is first in df.reset_index(level='name')? A) id  B) city  C) age  D) name Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/reset_index.jpg
- Video: frontend/public/reels/pandas/reset_index.mp4


---

# pandas: rolling_mean

## Title (pick one; first = recommended)

1. pandas rolling mean in 60 seconds: why the first rows are NaN #Shorts  (recommended)
2. Moving average in pandas, visualized #Shorts
3. pandas rolling: min_periods explained #Shorts

## Description

```
How df.rolling(3).mean() works: a window of three rows slides down the column and each row gets the mean of itself and the two before it. The first window − 1 rows are NaN because the window isn't full; min_periods=1 averages whatever is there.

Quiz: 7 daily temperatures. How many NaN rows does df.rolling(3).mean() start with?
A) 0  B) 1  C) 2  D) 3
(answer in the video)

Gotcha: min_periods sets the NaN gap. df.rolling(3).mean() → NaN, NaN, 13.17, …; min_periods=1 → 12.0, 13.25, 13.17, ….

Try it yourself: https://matrixview-puce.vercel.app/pandas/transform/rolling_mean?tab=animate

df.rolling(3).mean()

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas rolling, moving average, rolling mean, min_periods, time series, window functions, DataFrame, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: 7 daily temperatures. How many NaN rows does df.rolling(3).mean() start with? A) 0  B) 1  C) 2  D) 3 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/rolling_mean.jpg
- Video: frontend/public/reels/pandas/rolling_mean.mp4


---

# pandas: round

## Title (pick one; first = recommended)

1. pandas round in 60 seconds: why 0.125 becomes 0.12 #Shorts  (recommended)
2. pandas round visualized: round half to even #Shorts
3. pandas round vs Python round: 2.675 #Shorts

## Description

```
How df.round works: every numeric cell is rounded to the given number of decimals in place, text columns pass through, and the shape stays the same. Exact halves round to even, so 0.125 becomes 0.12. Because floats are inexact, pandas and plain Python can disagree: 2.675 gives 2.68 in pandas but 2.67 with round().

Quiz: weight holds 0.125. What does df.round(2) turn it into?
A) 0.13  B) 0.12  C) 0.1  D) 0.125
(answer in the video)

Gotcha: Halves can surprise you. round(2.675, 2) → 2.67 in plain Python; df.round(2) → 2.68 for that weight in pandas.

Try it yourself: https://matrixview-puce.vercel.app/pandas/transform/round?tab=animate

df.round(2)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas round, rounding, round half to even, bankers rounding, floating point, decimals, DataFrame, data cleaning, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: weight holds 0.125. What does df.round(2) turn it into? A) 0.13  B) 0.12  C) 0.1  D) 0.125 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/round.jpg
- Video: frontend/public/reels/pandas/round.mp4


---

# pandas: sample

## Title (pick one; first = recommended)

1. pandas sample in 60 seconds: random rows, same shape #Shorts  (recommended)
2. pandas sample visualized: random_state and replace #Shorts
3. pandas sample: n bigger than the frame raises #Shorts

## Description

```
How df.sample works: it draws n whole rows at random, keeping their index labels and every column, and random_state makes the draw repeatable. Asking for more rows than the frame has raises ValueError unless you pass replace=True.

Quiz: df is (6, 5). What is df.sample(n=3, random_state=0).shape?
A) (6, 5)  B) (3, 3)  C) (6, 3)  D) (3, 5)
(answer in the video)

Gotcha: n bigger than len(df) raises. df.sample(n=10) → ValueError: larger than population; df.sample(n=10, replace=True) → 10 rows, some repeated.

Try it yourself: https://matrixview-puce.vercel.app/pandas/create-inspect/sample?tab=animate

df.sample(n=3, random_state=0, replace=False)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas sample, random sample, random_state, replace, ValueError, pandas rows, DataFrame, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: df is (6, 5). What is df.sample(n=3, random_state=0).shape? A) (6, 5)  B) (3, 3)  C) (6, 3)  D) (3, 5) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/sample.jpg
- Video: frontend/public/reels/pandas/sample.mp4


---

# pandas: select_columns

## Title (pick one; first = recommended)

1. pandas select columns in 60 seconds: why double brackets #Shorts  (recommended)
2. pandas df[['a', 'b']] visualized #Shorts
3. pandas KeyError: you forgot the inner brackets #Shorts

## Description

```
How df[[...]] works: a list of column names picks those columns, in the list's order, and keeps every row and the index. Pass a list: df['city', 'units'] looks for a single column with a tuple name and raises KeyError.

Quiz: df is (4, 5). What is df[['city', 'units']].shape?
A) (2, 4)  B) (4, 5)  C) (4, 2)  D) (2, 2)
(answer in the video)

Gotcha: Two names need a list. df['city', 'units'] → KeyError: ('city', 'units'); df[['city', 'units']] → DataFrame with 2 columns.

Try it yourself: https://matrixview-puce.vercel.app/pandas/select/select_columns?tab=animate

df[['city', 'units']]

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas select columns, double brackets, subset DataFrame, KeyError, column selection, pandas indexing, DataFrame, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: df is (4, 5). What is df[['city', 'units']].shape? A) (2, 4)  B) (4, 5)  C) (4, 2)  D) (2, 2) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/select_columns.jpg
- Video: frontend/public/reels/pandas/select_columns.mp4


---

# pandas: set_index

## Title (pick one; first = recommended)

1. pandas set_index in 60 seconds: a column becomes the labels #Shorts  (recommended)
2. pandas set_index visualized: 4×4 becomes 4×3 #Shorts
3. pandas set_index doesn't change df (assign it back) #Shorts

## Description

```
How df.set_index works: the chosen column becomes the row labels and leaves the columns, so a 4 by 4 frame becomes 4 by 3. It returns a new frame, so assign it back to keep the change.

Quiz: df is (4, 4): id, name, city, age. What is df.set_index('name').shape?
A) (4, 4)  B) (3, 4)  C) (4, 3)  D) (4, 5)
(answer in the video)

Gotcha: It returns a copy. df.set_index('name') → df still has a name column; df = df.set_index('name') → now df is indexed by name.

Try it yourself: https://matrixview-puce.vercel.app/pandas/reshape/set_index?tab=animate

df.set_index('name', drop=True)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas set_index, pandas index, row labels, reset_index, DataFrame index, pandas copy, DataFrame, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: df is (4, 4): id, name, city, age. What is df.set_index('name').shape? A) (4, 4)  B) (3, 4)  C) (4, 3)  D) (4, 5) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/set_index.jpg
- Video: frontend/public/reels/pandas/set_index.mp4


---

# pandas: shift

## Title (pick one; first = recommended)

1. pandas shift in 60 seconds: where did my last value go? #Shorts  (recommended)
2. pandas shift visualized: lag a column by one row #Shorts
3. pandas shift vs shift with freq #Shorts

## Description

```
How df.shift works: values move down by the given number of rows while the index stays put, so each row holds the previous row's value. The first row becomes NaN and the last value falls off. Pass freq to shift the dates instead and keep every value.

Quiz: df.temp is 12.0, 14.5, 13.0, 17.5. What is the last row of df.shift(1)?
A) 17.5  B) NaN  C) 14.5  D) 13.0
(answer in the video)

Gotcha: shift moves values, not labels. df.shift(1) → 17.5 falls off the end; df.shift(1, freq='D') → dates move; all 4 values kept.

Try it yourself: https://matrixview-puce.vercel.app/pandas/transform/shift?tab=animate

df.shift(1)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas shift, lag, time series, previous row, shift freq, window functions, DataFrame, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: df.temp is 12.0, 14.5, 13.0, 17.5. What is the last row of df.shift(1)? A) 17.5  B) NaN  C) 14.5  D) 13.0 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/shift.jpg
- Video: frontend/public/reels/pandas/shift.mp4


---

# pandas: sort_index

## Title (pick one; first = recommended)

1. pandas sort_index in 60 seconds: sort by labels #Shorts  (recommended)
2. pandas sort_index vs sort_values, visualized #Shorts
3. pandas sort_index: why capitals come first #Shorts

## Description

```
How df.sort_index works: rows are reordered by their index labels instead of their values, and each row moves whole. Duplicate labels are allowed and keep their original order with a stable sort. Labels sort as text, so uppercase comes before lowercase; pass a key to sort case-insensitively.

Quiz: df is indexed by product: tea, coffee, coffee, tea, tea, cake. What is the first label after df.sort_index()?
A) cake  B) coffee  C) tea  D) an error
(answer in the video)

Gotcha: Capitals sort first. df.sort_index() → 'Tea' sorts before 'cake'; key=lambda i: i.str.lower() → cake, tea, Tea.

Try it yourself: https://matrixview-puce.vercel.app/pandas/transform/sort_index?tab=animate

df.sort_index(axis=0, ascending=True, kind='stable')

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas sort_index, sort by index, sort_values, stable sort, index labels, case insensitive sort, DataFrame, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: df is indexed by product: tea, coffee, coffee, tea, tea, cake. What is the first label after df.sort_index()? A) cake  B) coffee  C) tea  D) an error Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/sort_index.jpg
- Video: frontend/public/reels/pandas/sort_index.mp4


---

# pandas: sort_values

## Title (pick one; first = recommended)

1. pandas sort_values in 60 seconds: labels travel with rows #Shorts  (recommended)
2. pandas sort_values visualized #Shorts
3. After sorting, loc[0] is not the first row #Shorts

## Description

```
How df.sort_values works: rows are reordered by the values in a column, and each row moves whole, keeping its index label. The shape never changes. After sorting, .loc[0] is still the row labelled 0; use .iloc[0] for the first position.

Quiz: df has labels 0 to 5 and units 3, 5, 2, 7, 4, 1. After out = df.sort_values('units'), what is out.index[0]?
A) 0  B) 1  C) 5  D) an error
(answer in the video)

Gotcha: loc is a label, not a position. out.loc[0, 'units'] → 3: the row labelled 0; out.iloc[0]['units'] → 1: the first row after sorting.

Try it yourself: https://matrixview-puce.vercel.app/pandas/transform/sort_values?tab=animate

df.sort_values('units', ascending=True)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas sort_values, sort DataFrame, loc vs iloc, index labels, ascending, DataFrame, data analysis, pandas tutorial, pandas, Python, machine learning, MatrixView, visualization
```

## Pinned comment

```
Quiz time: df has labels 0 to 5 and units 3, 5, 2, 7, 4, 1. After out = df.sort_values('units'), what is out.index[0]? A) 0  B) 1  C) 5  D) an error Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/sort_values.jpg
- Video: frontend/public/reels/pandas/sort_values.mp4


---

# pandas: stack

## Title (pick one; first = recommended)

1. pandas stack in 60 seconds: wide to tall #Shorts  (recommended)
2. pandas stack visualized: columns become an index level #Shorts
3. pandas 3 stack keeps NaN now #Shorts

## Description

```
How df.stack works: the column labels fold into a new inner index level, so a 4 by 3 frame becomes a Series of 12 values indexed by name and subject. In pandas 3 stack keeps missing values; chain dropna() to remove them.

Quiz: df is 4 students × 3 subjects (index: name). What does df.stack() return?
A) a 4×3 DataFrame  B) a Series of 12 values  C) a 3×4 DataFrame  D) a Series of 4 values
(answer in the video)

Gotcha: pandas 3 stack keeps NaN. d.stack() → 12 values, NaN kept; d.stack().dropna() → 11 values, NaN gone.

Try it yourself: https://matrixview-puce.vercel.app/pandas/reshape/stack?tab=animate

df.stack()

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas stack, unstack, MultiIndex, reshape data, wide to long, pandas 3, NaN, data analysis, pandas, DataFrame, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: df is 4 students × 3 subjects (index: name). What does df.stack() return? A) a 4×3 DataFrame  B) a Series of 12 values  C) a 3×4 DataFrame  D) a Series of 4 values Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/stack.jpg
- Video: frontend/public/reels/pandas/stack.mp4


---

# pandas: str_contains

## Title (pick one; first = recommended)

1. pandas str.contains in 60 seconds: it's a regex #Shorts  (recommended)
2. pandas str.contains visualized: a True/False mask #Shorts
3. pandas str.contains: regex=False for literal dots #Shorts

## Description

```
How Series.str.contains works: each string is tested against a pattern and becomes True or False, giving a mask with the same index. The pattern is a regular expression by default, so 'e$' means ends with e and '.' matches anything; pass regex=False to search for the literal text.

Quiz: s is tea, coffee, coffee, tea, tea, cake. How many True values does s.str.contains('e$') give?
A) 6  B) 0  C) 2  D) 3
(answer in the video)

Gotcha: Patterns are regex by default. s.str.contains('.') → True for every row; contains('.', regex=False) → only a real dot matches.

Try it yourself: https://matrixview-puce.vercel.app/pandas/transform/str_contains?tab=animate

s.str.contains('e$')

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas str.contains, regex, string matching, boolean mask, filter rows, text data, pandas Series, data cleaning, pandas, DataFrame, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: s is tea, coffee, coffee, tea, tea, cake. How many True values does s.str.contains('e$') give? A) 6  B) 0  C) 2  D) 3 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/str_contains.jpg
- Video: frontend/public/reels/pandas/str_contains.mp4


---

# pandas: str_upper

## Title (pick one; first = recommended)

1. pandas str.upper in 60 seconds: the .str accessor #Shorts  (recommended)
2. pandas string methods visualized: str.upper #Shorts
3. Why s.upper() fails in pandas #Shorts

## Description

```
How Series.str.upper works: the .str accessor runs a string method on every cell, so Ana, Ben, Chen, Dev become ANA, BEN, CHEN, DEV with the same index. A Series has no .upper() of its own. In a mixed column, non-strings become NaN; cast with astype(str) first to keep them.

Quiz: s is Ana, Ben, Chen, Dev. Which call returns ANA, BEN, CHEN, DEV?
A) s.upper()  B) s.capitalize()  C) s.str.upper()  D) s.str().upper()
(answer in the video)

Gotcha: Non-strings become NaN. pd.Series(['ana', 5]).str.upper() → 'ANA', NaN: the 5 is lost; .astype(str).str.upper() → 'ANA', '5'.

Try it yourself: https://matrixview-puce.vercel.app/pandas/transform/str_upper?tab=animate

s.str.upper()

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas str, str.upper, string methods, str accessor, text data, data cleaning, pandas Series, pandas tutorial, pandas, DataFrame, Python, machine learning, MatrixView, visualization
```

## Pinned comment

```
Quiz time: s is Ana, Ben, Chen, Dev. Which call returns ANA, BEN, CHEN, DEV? A) s.upper()  B) s.capitalize()  C) s.str.upper()  D) s.str().upper() Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/str_upper.jpg
- Video: frontend/public/reels/pandas/str_upper.mp4


---

# pandas: sum

## Title (pick one; first = recommended)

1. pandas sum in 60 seconds: which way does axis go? #Shorts  (recommended)
2. pandas df.sum(axis) visualized #Shorts
3. Why pandas sums an empty column to 0 (min_count) #Shorts

## Description

```
How df.sum works: with axis='index' each column's values are added down the rows, so a four by three score table becomes three totals, one per subject. A column with no values sums to 0; pass min_count=1 to get NaN instead.

Quiz: 4 students, 3 subjects. What is df.sum()['math']?
A) 247  B) 302  C) 311  D) 77.75
(answer in the video)

Gotcha: An empty sum is 0, not NaN. pd.Series([np.nan]).sum() → 0.0: looks like real data; .sum(min_count=1) → NaN when nothing was added.

Try it yourself: https://matrixview-puce.vercel.app/pandas/aggregate/sum?tab=animate

df.sum(axis='index')

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas sum, axis, min_count, aggregation, NaN, DataFrame, python pandas, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: 4 students, 3 subjects. What is df.sum()['math']? A) 247  B) 302  C) 311  D) 77.75 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/sum.jpg
- Video: frontend/public/reels/pandas/sum.mp4


---

# pandas: swaplevel

## Title (pick one; first = recommended)

1. pandas swaplevel in 60 seconds: flip a MultiIndex #Shorts  (recommended)
2. pandas swaplevel visualized: which label comes first? #Shorts
3. pandas swaplevel doesn't sort: chain sort_index #Shorts

## Description

```
How swaplevel works: the two levels of a MultiIndex trade places, and every value moves with its label pair. Nothing is added or lost. swaplevel alone keeps the old order, so chain sort_index to group the new outer level.

Quiz: s is indexed by (name, subject). What is s.swaplevel().sort_index(level='subject').index[0]?
A) ('Ana', 'chem')  B) ('chem', 'Ana')  C) ('math', 'Ana')  D) ('chem', 'Ben')
(answer in the video)

Gotcha: swaplevel doesn't sort. s.swaplevel() → chem, math, physics, chem, …; s.swaplevel().sort_index() → chem, chem, math, math, ….

Try it yourself: https://matrixview-puce.vercel.app/pandas/reshape/swaplevel?tab=animate

s.swaplevel().sort_index(level='subject')

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas swaplevel, MultiIndex, hierarchical index, sort_index, index levels, pandas Series, DataFrame, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: s is indexed by (name, subject). What is s.swaplevel().sort_index(level='subject').index[0]? A) ('Ana', 'chem')  B) ('chem', 'Ana')  C) ('math', 'Ana')  D) ('chem', 'Ben') Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/swaplevel.jpg
- Video: frontend/public/reels/pandas/swaplevel.mp4


---

# pandas: tail

## Title (pick one; first = recommended)

1. pandas tail in 60 seconds: which rows come back? #Shorts  (recommended)
2. pandas tail visualized: the last n rows #Shorts
3. pandas tail(-3) is not what you think #Shorts

## Description

```
How df.tail works: it returns the last n rows by position, in their original order, with their index labels unchanged. A negative n means every row except the first n.

Quiz: df has 10 rows labelled 0 to 9. Which index labels does df.tail(3) keep?
A) 0, 1, 2  B) 9, 8, 7  C) 7, 8, 9  D) 1, 2, 3
(answer in the video)

Gotcha: tail(-3) is all but the first 3. df.tail(-3) → 7 rows: labels 3 to 9; df.tail(3) → 3 rows: labels 7, 8, 9.

Try it yourself: https://matrixview-puce.vercel.app/pandas/create-inspect/tail?tab=animate

df.tail(3)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas tail, df.tail, pandas head, DataFrame rows, pandas index, python pandas, DataFrame, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: df has 10 rows labelled 0 to 9. Which index labels does df.tail(3) keep? A) 0, 1, 2  B) 9, 8, 7  C) 7, 8, 9  D) 1, 2, 3 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/tail.jpg
- Video: frontend/public/reels/pandas/tail.mp4


---

# pandas: transpose

## Title (pick one; first = recommended)

1. pandas transpose in 60 seconds: rows become columns #Shorts  (recommended)
2. pandas .T visualized: 4×3 becomes 3×4 #Shorts
3. pandas transpose turns mixed columns into object #Shorts

## Description

```
How df.T works: rows and columns swap, so a 4 by 3 frame becomes 3 by 4 and the value at row r, column c moves to row c, column r. If the frame mixes text and numbers, every transposed column becomes object dtype.

Quiz: df has Chen's row: math 85, physics 91, chem 88. In out = df.T, what is out.loc['physics', 'Chen']?
A) 85  B) 88  C) 91  D) 68
(answer in the video)

Gotcha: Mixed types become object. df.reset_index().T → every column is object; df.T → all numbers: stays int64.

Try it yourself: https://matrixview-puce.vercel.app/pandas/reshape/transpose?tab=animate

df.T

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas transpose, df.T, transpose, rows and columns, object dtype, reshape data, DataFrame, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: df has Chen's row: math 85, physics 91, chem 88. In out = df.T, what is out.loc['physics', 'Chen']? A) 85  B) 88  C) 91  D) 68 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/transpose.jpg
- Video: frontend/public/reels/pandas/transpose.mp4


---

# pandas: unique

## Title (pick one; first = recommended)

1. pandas unique in 60 seconds: what order comes back? #Shorts  (recommended)
2. pandas unique visualized: first appearance wins #Shorts
3. pandas: DataFrame has no unique() method #Shorts

## Description

```
How Series.unique works: it scans the column from the top and keeps each value the first time it appears, so the result is in order of appearance, not sorted. DataFrames have no unique method; use a column, or drop_duplicates for whole rows.

Quiz: city is Paris, Tokyo, Paris, Lima, Tokyo, Paris. What does df['city'].unique() give?
A) Paris, Tokyo, Lima  B) Lima, Paris, Tokyo  C) Paris, Paris, Paris  D) Lima, Tokyo, Paris
(answer in the video)

Gotcha: DataFrame has no .unique(). df.unique() → AttributeError; df.drop_duplicates() → unique whole rows.

Try it yourself: https://matrixview-puce.vercel.app/pandas/create-inspect/unique?tab=animate

df['city'].unique()

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas unique, unique values, drop_duplicates, pandas Series, distinct values, AttributeError, DataFrame, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: city is Paris, Tokyo, Paris, Lima, Tokyo, Paris. What does df['city'].unique() give? A) Paris, Tokyo, Lima  B) Lima, Paris, Tokyo  C) Paris, Paris, Paris  D) Lima, Tokyo, Paris Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/unique.jpg
- Video: frontend/public/reels/pandas/unique.mp4


---

# pandas: unstack

## Title (pick one; first = recommended)

1. pandas unstack in 60 seconds: tall to wide #Shorts  (recommended)
2. pandas unstack visualized: an index level becomes columns #Shorts
3. pandas unstack: missing pairs turn ints into floats #Shorts

## Description

```
How s.unstack works: one index level moves up to become the column headers, and each value lands in the cell of its remaining row key and its new column key, so six scores become a 2 by 3 table. Missing pairs become NaN, which turns integer columns into floats.

Quiz: s has 6 scores indexed by (name, subject): 2 names, 3 subjects. What is s.unstack(level='subject').shape?
A) (2, 3)  B) (3, 2)  C) (6, 1)  D) (1, 6)
(answer in the video)

Gotcha: A missing pair makes NaN. s.drop(('Ben', 'math')) → drop one pair, then unstack; .unstack('subject') → (Ben, math) is NaN, floats.

Try it yourself: https://matrixview-puce.vercel.app/pandas/reshape/unstack?tab=animate

s.unstack(level='subject')

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas unstack, pandas stack, MultiIndex, reshape data, long to wide, NaN, pandas Series, data analysis, pandas, DataFrame, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: s has 6 scores indexed by (name, subject): 2 names, 3 subjects. What is s.unstack(level='subject').shape? A) (2, 3)  B) (3, 2)  C) (6, 1)  D) (1, 6) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/unstack.jpg
- Video: frontend/public/reels/pandas/unstack.mp4


---

# pandas: value_counts

## Title (pick one; first = recommended)

1. pandas value_counts in 60 seconds: count every value #Shorts  (recommended)
2. pandas value_counts visualized: bucket and count #Shorts
3. pandas value_counts skips NaN (dropna=False) #Shorts

## Description

```
How s.value_counts works: equal values are bucketed together and each bucket is counted, giving one row per distinct value, sorted from most to least frequent. Missing values are skipped unless you pass dropna=False.

Quiz: s is 6 cities: Paris ×3, Tokyo ×2, Lima ×1. What is the first row of s.value_counts()?
A) Lima 1  B) Paris 3  C) Paris 1  D) Tokyo 2
(answer in the video)

Gotcha: NaN is skipped by default. s.value_counts() → a missing city is not counted; s.value_counts(dropna=False) → NaN gets its own count.

Try it yourself: https://matrixview-puce.vercel.app/pandas/create-inspect/value_counts?tab=animate

s.value_counts(normalize=False, ascending=False)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas value_counts, value_counts, count values, frequency table, dropna, NaN, pandas Series, data analysis, pandas, DataFrame, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: s is 6 cities: Paris ×3, Tokyo ×2, Lima ×1. What is the first row of s.value_counts()? A) Lima 1  B) Paris 3  C) Paris 1  D) Tokyo 2 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/value_counts.jpg
- Video: frontend/public/reels/pandas/value_counts.mp4


---

# pandas: where

## Title (pick one; first = recommended)

1. pandas where in 60 seconds: keep what's True #Shorts  (recommended)
2. pandas df.where visualized: how many scores survive? #Shorts
3. pandas where vs mask: keep vs hide #Shorts

## Description

```
How DataFrame.where works: each cell is tested by the condition; cells where it is True keep their value and the rest become NaN. The shape never changes. mask does the opposite: it hides the True cells.

Quiz: df holds 12 scores. How many cells of df.where(df › 80) are not NaN?
A) 6  B) 7  C) 3  D) 5
(answer in the video)

Gotcha: where keeps; mask hides. df.where(df › 80) → keeps the scores over 80; df.mask(df › 80) → hides the scores over 80.

Try it yourself: https://matrixview-puce.vercel.app/pandas/select/where?tab=animate

df.where(df › 80)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas where, pandas mask, conditional replace, NaN, boolean mask, data cleaning, DataFrame, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: df holds 12 scores. How many cells of df.where(df › 80) are not NaN? A) 6  B) 7  C) 3  D) 5 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/where.jpg
- Video: frontend/public/reels/pandas/where.mp4
