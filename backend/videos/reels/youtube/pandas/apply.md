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
