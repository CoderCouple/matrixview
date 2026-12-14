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
