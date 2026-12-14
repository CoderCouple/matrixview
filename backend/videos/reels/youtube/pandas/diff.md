# pandas: diff

## Title (pick one; first = recommended)

1. pandas diff in 60 seconds: day-to-day change #Shorts  (recommended)
2. pandas diff visualized: this row minus the one above #Shorts
3. Why pandas diff turns ints into floats #Shorts

## Description

```
How df.diff works: each row is its value minus the value one row above, so seven temperatures give seven day-to-day changes and the first is NaN. That NaN makes an integer column float; fill it and cast back with astype if you need ints.

Quiz: df.temp is 12, 14.5, 13, 17.5, 16, 19, 18.5. With df.diff(1), what is the March 4 row?
A) 4.5  B) 17.5  C) -4.5  D) 30.5
(answer in the video)

Gotcha: diff turns ints into floats. pd.Series([3, 5, 2]).diff() → float64: NaN, 2.0, -3.0; .diff().fillna(0).astype(int) → int64: 0, 2, -3.

Try it yourself: https://matrixview-puce.vercel.app/pandas/transform/diff?tab=animate

df.diff(1)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas diff, difference, time series, day over day, NaN, astype, DataFrame, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: df.temp is 12, 14.5, 13, 17.5, 16, 19, 18.5. With df.diff(1), what is the March 4 row? A) 4.5  B) 17.5  C) -4.5  D) 30.5 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/diff.jpg
- Video: frontend/public/reels/pandas/diff.mp4
