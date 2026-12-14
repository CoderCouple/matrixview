# pandas: concat_columns

## Title (pick one; first = recommended)

1. pandas concat axis=1 in 60 seconds: how many rows? #Shorts  (recommended)
2. pd.concat side by side visualized #Shorts
3. pandas concat axis=1 aligns on the index #Shorts

## Description

```
How pd.concat(axis=1) works: tables are placed side by side and rows are matched by index label, not position. Labels missing on one side get NaN, which can turn int columns into floats. join='inner' keeps only shared labels.

Quiz: people has index 1–4, contacts has 2, 3, 5. How many rows does pd.concat([people, contacts], axis=1) have?
A) 4  B) 5  C) 3  D) 7
(answer in the video)

Gotcha: NaN turns age into floats. out['age'].dtype → float64: id 5 has no age; join='inner' → 2 rows: ids 2 and 3 only.

Try it yourself: https://matrixview-puce.vercel.app/pandas/combine/concat_columns?tab=animate

pd.concat([people, contacts], axis=1, join='outer')

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas concat, pd.concat, axis=1, index alignment, outer join, NaN, DataFrame, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: people has index 1–4, contacts has 2, 3, 5. How many rows does pd.concat([people, contacts], axis=1) have? A) 4  B) 5  C) 3  D) 7 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/concat_columns.jpg
- Video: frontend/public/reels/pandas/concat_columns.mp4
