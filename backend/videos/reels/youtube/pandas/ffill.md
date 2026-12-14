# pandas: ffill

## Title (pick one; first = recommended)

1. pandas ffill in 60 seconds: why the first gap stays NaN #Shorts  (recommended)
2. pandas forward fill visualized #Shorts
3. pandas 3: fillna(method='ffill') is gone, use ffill #Shorts

## Description

```
How df.ffill works: each missing cell takes the last valid value above it in the same column, so the shape never changes. A gap in the first row has nothing above it and stays NaN. In pandas 3, fillna(method='ffill') raises; call ffill directly.

Quiz: humid starts NaN, 68, 66, NaN. After df.ffill(), what is humid on 2026-04-01?
A) NaN  B) 68.0  C) 0.0  D) 63.0
(answer in the video)

Gotcha: fillna(method=) is gone. df.fillna(method='ffill') → TypeError: no keyword 'method'; df.ffill() → the same fill, the modern way.

Try it yourself: https://matrixview-puce.vercel.app/pandas/clean/ffill?tab=animate

df.ffill(limit=None)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas ffill, forward fill, missing values, NaN, fillna, time series, DataFrame, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: humid starts NaN, 68, 66, NaN. After df.ffill(), what is humid on 2026-04-01? A) NaN  B) 68.0  C) 0.0  D) 63.0 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/ffill.jpg
- Video: frontend/public/reels/pandas/ffill.mp4
