# pandas: dt_day_name

## Title (pick one; first = recommended)

1. pandas dt.day_name in 60 seconds: dates to weekdays #Shorts  (recommended)
2. pandas .dt accessor visualized: day_name #Shorts
3. pandas: Can only use .dt accessor with datetimelike values #Shorts

## Description

```
How Series.dt.day_name works: the .dt accessor reads each datetime and returns its weekday as text, keeping the same index and length, so a week from Monday 2026-01-05 gives Monday through Sunday. .dt only works on real datetimes; parse strings with pd.to_datetime first.

Quiz: s runs 2026-01-05 (a Monday) to 2026-01-11. What does s.dt.day_name() give for 2026-01-10?
A) Saturday  B) Friday  C) Sunday  D) Monday
(answer in the video)

Gotcha: .dt needs datetimes. s.astype(str).dt.day_name() → AttributeError: not datetimes; pd.to_datetime(s).dt.day_name() → parse first, then .dt.

Try it yourself: https://matrixview-puce.vercel.app/pandas/transform/dt_day_name?tab=animate

s.dt.day_name()

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas dt, day_name, weekday, datetime, to_datetime, dt accessor, time series, pandas Series, pandas, DataFrame, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: s runs 2026-01-05 (a Monday) to 2026-01-11. What does s.dt.day_name() give for 2026-01-10? A) Saturday  B) Friday  C) Sunday  D) Monday Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/dt_day_name.jpg
- Video: frontend/public/reels/pandas/dt_day_name.mp4
