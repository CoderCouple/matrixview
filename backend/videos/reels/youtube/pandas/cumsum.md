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
