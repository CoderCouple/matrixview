# pandas: groupby_agg

## Title (pick one; first = recommended)

1. pandas groupby in 60 seconds: split, apply, combine #Shorts  (recommended)
2. How many rows does groupby return? pandas visualized #Shorts
3. pandas groupby drops NaN keys (dropna=False) #Shorts

## Description

```
How df.groupby works: rows with the same key form a group, each group's values are aggregated (here summed), and the result has one row per distinct key, sorted. Six sales in three cities give three rows. Rows with a missing key are dropped unless you pass dropna=False.

Quiz: 6 sales rows, 3 cities. How many rows does df.groupby('city')['units'].sum() return?
A) 6  B) 3  C) 1  D) 5
(answer in the video)

Gotcha: Missing keys are dropped. df.groupby('city').sum() → a NaN city disappears; df.groupby('city', dropna=False) → NaN gets its own group.

Try it yourself: https://matrixview-puce.vercel.app/pandas/aggregate/groupby_agg?tab=animate

df.groupby('city')['units'].agg('sum')

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas groupby, groupby, split apply combine, pandas agg, pandas sum, dropna, DataFrame, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: 6 sales rows, 3 cities. How many rows does df.groupby('city')['units'].sum() return? A) 6  B) 3  C) 1  D) 5 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/groupby_agg.jpg
- Video: frontend/public/reels/pandas/groupby_agg.mp4
