# pandas: pivot

## Title (pick one; first = recommended)

1. pandas pivot in 60 seconds: long to wide #Shorts  (recommended)
2. pandas pivot visualized: where each value lands #Shorts
3. pandas pivot vs pivot_table: duplicate entries #Shorts

## Description

```
How df.pivot works: values of the index column become rows, values of the columns column become columns, and each value lands in the cell of its two keys. Six long rows become a 2 by 3 table. Duplicate key pairs raise ValueError; pivot_table aggregates them instead.

Quiz: Ben scored chem 80, math 72, physics 68. In df.pivot(index='name', columns='subject', values='score'), what is at (Ben, math)?
A) 72  B) 80  C) 68  D) NaN
(answer in the video)

Gotcha: Duplicate pairs raise. df.pivot(...) → ValueError: duplicate entries; df.pivot_table(..., aggfunc='sum') → duplicates are added up.

Try it yourself: https://matrixview-puce.vercel.app/pandas/reshape/pivot?tab=animate

df.pivot(index='name', columns='subject', values='score')

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas pivot, pivot_table, long to wide, reshape data, ValueError, duplicate entries, DataFrame, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: Ben scored chem 80, math 72, physics 68. In df.pivot(index='name', columns='subject', values='score'), what is at (Ben, math)? A) 72  B) 80  C) 68  D) NaN Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/pivot.jpg
- Video: frontend/public/reels/pandas/pivot.mp4
