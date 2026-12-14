# pandas: merge_left_right_on

## Title (pick one; first = recommended)

1. pandas merge left_on right_on in 60 seconds #Shorts  (recommended)
2. pd.merge with different key names visualized #Shorts
3. pandas merge: why you get two key columns #Shorts

## Description

```
How pd.merge with left_on and right_on works: rows pair up when the two key columns are equal, even though they have different names. Both key columns stay in the result. Keys must share a dtype, or pandas raises a ValueError.

Quiz: people has 4 columns, cities has 2. How many columns does pd.merge(people, cities, left_on='city', right_on='town') have?
A) 6  B) 5  C) 4  D) 7
(answer in the video)

Gotcha: Key dtypes must match. left_on='id', right_on='town' → ValueError: int64 vs str keys; .astype(str) → cast keys to one dtype first.

Try it yourself: https://matrixview-puce.vercel.app/pandas/combine/merge_left_right_on?tab=animate

pd.merge(people, cities, left_on='city', right_on='town', how='inner')

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas merge, left_on, right_on, inner join, pd.merge, join keys, DataFrame, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: people has 4 columns, cities has 2. How many columns does pd.merge(people, cities, left_on='city', right_on='town') have? A) 6  B) 5  C) 4  D) 7 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/merge_left_right_on.jpg
- Video: frontend/public/reels/pandas/merge_left_right_on.mp4
