# pandas: astype

## Title (pick one; first = recommended)

1. pandas astype in 60 seconds: int to float #Shorts  (recommended)
2. pandas astype visualized: what changes? #Shorts
3. pandas astype(int) fails on NaN: use Int64 #Shorts

## Description

```
How df.astype works: the chosen columns are converted to a new dtype cell by cell, and the shape never changes. Casting a column with NaN to int raises; use the nullable 'Int64' dtype instead.

Quiz: units is int64: 3, 5, 2, 7. What is out['units'].tolist() after astype(float64)?
A) [3, 5, 2, 7]  B) [3.0, 5.0, 2.0, 7.0]  C) ['3', '5', '2', '7']  D) an error
(answer in the video)

Gotcha: NaN can't become a plain int. pd.Series([1, None]).astype(int) → IntCastingNaNError; .astype('Int64') → 1 and NA: nullable integers.

Try it yourself: https://matrixview-puce.vercel.app/pandas/clean/astype?tab=animate

df.astype(dict(units='float64'))

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas astype, dtype, float64, Int64, nullable integer, type conversion, DataFrame, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: units is int64: 3, 5, 2, 7. What is out['units'].tolist() after astype(float64)? A) [3, 5, 2, 7]  B) [3.0, 5.0, 2.0, 7.0]  C) ['3', '5', '2', '7']  D) an error Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/astype.jpg
- Video: frontend/public/reels/pandas/astype.mp4
