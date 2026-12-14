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
