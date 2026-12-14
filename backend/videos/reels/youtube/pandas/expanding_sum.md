# pandas: expanding_sum

## Title (pick one; first = recommended)

1. pandas expanding sum in 60 seconds: a window that grows #Shorts  (recommended)
2. pandas expanding vs rolling, visualized #Shorts
3. pandas expanding min_periods explained #Shorts

## Description

```
How df.expanding().sum() works: the window starts at the first row and grows by one row each step, so every row holds the sum of everything so far and the last row is the total, 110.5. min_periods sets how many rows are needed before a result; larger values give leading NaN.

Quiz: df.temp is 12, 14.5, 13, 17.5, 16, 19, 18.5. What is the last row of df.expanding().sum()?
A) 18.5  B) 37.5  C) 92.0  D) 110.5
(answer in the video)

Gotcha: min_periods makes leading NaN. df.expanding(3).sum() → NaN, NaN, 39.5, …; df.expanding(1).sum() → 12.0, 26.5, 39.5, ….

Try it yourself: https://matrixview-puce.vercel.app/pandas/transform/expanding_sum?tab=animate

df.expanding(min_periods=1).sum()

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas expanding, expanding sum, running total, rolling vs expanding, min_periods, window functions, time series, DataFrame, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: df.temp is 12, 14.5, 13, 17.5, 16, 19, 18.5. What is the last row of df.expanding().sum()? A) 18.5  B) 37.5  C) 92.0  D) 110.5 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/expanding_sum.jpg
- Video: frontend/public/reels/pandas/expanding_sum.mp4
