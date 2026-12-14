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
