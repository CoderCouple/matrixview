# pandas: nunique

## Title (pick one; first = recommended)

1. pandas nunique in 60 seconds: NaN doesn't count #Shorts  (recommended)
2. pandas nunique visualized: one count per column #Shorts
3. pandas nunique vs len(unique()) #Shorts

## Description

```
How df.nunique works: each column collapses to the number of distinct values in it, so a 6 by 5 table gives five counts. Missing values are skipped by default, which is why len(unique()) can be one larger.

Quiz: units is 3, 5, NaN, 7, 4, 1. What is df.nunique()['units']?
A) 6  B) 4  C) 5  D) 1
(answer in the video)

Gotcha: len(unique()) counts NaN. len(df['units'].unique()) → 6: NaN is included; df['units'].nunique() → 5: NaN is skipped.

Try it yourself: https://matrixview-puce.vercel.app/pandas/create-inspect/nunique?tab=animate

df.nunique(dropna=True)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas nunique, unique values, pandas unique, distinct count, NaN, dropna, DataFrame, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: units is 3, 5, NaN, 7, 4, 1. What is df.nunique()['units']? A) 6  B) 4  C) 5  D) 1 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/nunique.jpg
- Video: frontend/public/reels/pandas/nunique.mp4
