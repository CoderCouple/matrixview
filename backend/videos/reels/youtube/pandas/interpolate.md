# pandas: interpolate

## Title (pick one; first = recommended)

1. pandas interpolate in 60 seconds: fill gaps with a line #Shorts  (recommended)
2. pandas interpolate visualized: linear vs time #Shorts
3. pandas interpolate ignores your dates (unless you ask) #Shorts

## Description

```
How df.interpolate works: each gap is filled on a straight line between the valid values around it, and every other cell is copied unchanged. Linear treats rows as equally spaced; method='time' uses the real dates in a DatetimeIndex.

Quiz: temp is 12, NaN, NaN, 15. After df.interpolate(), what is temp on 2026-04-02?
A) 12.0  B) 13.5  C) 15.0  D) 13.0
(answer in the video)

Gotcha: linear ignores the dates. df.interpolate() → 13.0: rows equally spaced; df.interpolate(method='time') → 12.75: uses the real dates.

Try it yourself: https://matrixview-puce.vercel.app/pandas/clean/interpolate?tab=animate

df.interpolate(method='linear', limit_direction='forward')

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas interpolate, missing values, linear interpolation, time series, NaN, DatetimeIndex, DataFrame, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: temp is 12, NaN, NaN, 15. After df.interpolate(), what is temp on 2026-04-02? A) 12.0  B) 13.5  C) 15.0  D) 13.0 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/interpolate.jpg
- Video: frontend/public/reels/pandas/interpolate.mp4
