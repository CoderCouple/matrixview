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
