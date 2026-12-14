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
