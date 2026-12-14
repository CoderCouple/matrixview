# pandas: pct_change

## Title (pick one; first = recommended)

1. pandas pct_change in 60 seconds: fraction, not percent #Shorts  (recommended)
2. pandas pct_change visualized: day-over-day growth #Shorts
3. pandas 3 pct_change no longer fills gaps #Shorts

## Description

```
How df.pct_change works: each row is its value divided by the previous row's value, minus one, so 12 to 14.5 gives 0.2083 (a fraction; multiply by 100 for percent). The first row is NaN. Since pandas 3 missing values are not forward-filled first, so call ffill yourself if you need that.

Quiz: df.temp starts 12.0, 14.5, … What is the March 2 row of df.pct_change()?
A) 2.5  B) 20.83  C) 0.2083  D) 1.2083
(answer in the video)

Gotcha: Gaps are not filled any more. s.pct_change() → 10, NaN, 12 → NaN, NaN, NaN; s.ffill().pct_change() → NaN, 0.0, 0.2.

Try it yourself: https://matrixview-puce.vercel.app/pandas/transform/pct_change?tab=animate

df.pct_change(periods=1)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas pct_change, percent change, growth rate, time series, ffill, pandas 3, DataFrame, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: df.temp starts 12.0, 14.5, … What is the March 2 row of df.pct_change()? A) 2.5  B) 20.83  C) 0.2083  D) 1.2083 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/pct_change.jpg
- Video: frontend/public/reels/pandas/pct_change.mp4
