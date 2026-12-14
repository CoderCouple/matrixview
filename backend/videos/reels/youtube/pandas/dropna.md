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
