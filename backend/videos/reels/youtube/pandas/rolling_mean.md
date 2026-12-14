# pandas: rolling_mean

## Title (pick one; first = recommended)

1. pandas rolling mean in 60 seconds: why the first rows are NaN #Shorts  (recommended)
2. Moving average in pandas, visualized #Shorts
3. pandas rolling: min_periods explained #Shorts

## Description

```
How df.rolling(3).mean() works: a window of three rows slides down the column and each row gets the mean of itself and the two before it. The first window − 1 rows are NaN because the window isn't full; min_periods=1 averages whatever is there.

Quiz: 7 daily temperatures. How many NaN rows does df.rolling(3).mean() start with?
A) 0  B) 1  C) 2  D) 3
(answer in the video)

Gotcha: min_periods sets the NaN gap. df.rolling(3).mean() → NaN, NaN, 13.17, …; min_periods=1 → 12.0, 13.25, 13.17, ….

Try it yourself: https://matrixview-puce.vercel.app/pandas/transform/rolling_mean?tab=animate

df.rolling(3).mean()

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas rolling, moving average, rolling mean, min_periods, time series, window functions, DataFrame, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: 7 daily temperatures. How many NaN rows does df.rolling(3).mean() start with? A) 0  B) 1  C) 2  D) 3 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/rolling_mean.jpg
- Video: frontend/public/reels/pandas/rolling_mean.mp4
