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
