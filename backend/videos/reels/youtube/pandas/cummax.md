# pandas: cummax

## Title (pick one; first = recommended)

1. pandas cummax in 60 seconds: the running maximum #Shorts  (recommended)
2. pandas cummax visualized: highest value so far #Shorts
3. pandas cummax vs rolling max #Shorts

## Description

```
How df.cummax works: each row holds the largest value seen from the top down to that row, so the result only rises or stays flat. Seven temperatures give seven running highs. For the maximum of a recent window only, use rolling(n).max() instead.

Quiz: df.temp is 12, 14.5, 13, 17.5, 16, 19, 18.5. What is the March 3 row of df.cummax()?
A) 14.5  B) 13.0  C) 12.0  D) 27.5
(answer in the video)

Gotcha: cummax never forgets. df.cummax() → …, 19.0, 19.0 forever; df.rolling(3).max() → max of the last 3 rows only.

Try it yourself: https://matrixview-puce.vercel.app/pandas/transform/cummax?tab=animate

df.cummax()

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas cummax, running maximum, cumulative max, rolling max, time series, window functions, DataFrame, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: df.temp is 12, 14.5, 13, 17.5, 16, 19, 18.5. What is the March 3 row of df.cummax()? A) 14.5  B) 13.0  C) 12.0  D) 27.5 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/cummax.jpg
- Video: frontend/public/reels/pandas/cummax.mp4
