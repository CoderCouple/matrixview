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
