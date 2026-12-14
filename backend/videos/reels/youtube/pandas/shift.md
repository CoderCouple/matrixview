# pandas: shift

## Title (pick one; first = recommended)

1. pandas shift in 60 seconds: where did my last value go? #Shorts  (recommended)
2. pandas shift visualized: lag a column by one row #Shorts
3. pandas shift vs shift with freq #Shorts

## Description

```
How df.shift works: values move down by the given number of rows while the index stays put, so each row holds the previous row's value. The first row becomes NaN and the last value falls off. Pass freq to shift the dates instead and keep every value.

Quiz: df.temp is 12.0, 14.5, 13.0, 17.5. What is the last row of df.shift(1)?
A) 17.5  B) NaN  C) 14.5  D) 13.0
(answer in the video)

Gotcha: shift moves values, not labels. df.shift(1) → 17.5 falls off the end; df.shift(1, freq='D') → dates move; all 4 values kept.

Try it yourself: https://matrixview-puce.vercel.app/pandas/transform/shift?tab=animate

df.shift(1)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas shift, lag, time series, previous row, shift freq, window functions, DataFrame, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: df.temp is 12.0, 14.5, 13.0, 17.5. What is the last row of df.shift(1)? A) 17.5  B) NaN  C) 14.5  D) 13.0 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/shift.jpg
- Video: frontend/public/reels/pandas/shift.mp4
