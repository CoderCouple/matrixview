# pandas: nsmallest

## Title (pick one; first = recommended)

1. pandas nsmallest in 60 seconds: bottom n rows #Shorts  (recommended)
2. pandas nsmallest visualized: which labels come back? #Shorts
3. pandas nsmallest fails on text columns #Shorts

## Description

```
How df.nsmallest works: the n rows with the smallest values in a column are returned, smallest first, each whole row with its original label. It needs a numeric or date column; for text, use sort_values then head.

Quiz: df has labels 0 to 5 and units 3, 5, 2, 7, 4, 1. What is list(df.nsmallest(3, 'units').index)?
A) [0, 1, 2]  B) [5, 2, 0]  C) [0, 2, 5]  D) [5, 3, 1]
(answer in the video)

Gotcha: Numbers only, not text. df.nsmallest(2, 'city') → TypeError: dtype str; df.sort_values('city').head(2) → works for text.

Try it yourself: https://matrixview-puce.vercel.app/pandas/select/nsmallest?tab=animate

df.nsmallest(3, 'units', keep='first')

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas nsmallest, bottom n rows, sort_values, head, ranking, index labels, DataFrame, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: df has labels 0 to 5 and units 3, 5, 2, 7, 4, 1. What is list(df.nsmallest(3, 'units').index)? A) [0, 1, 2]  B) [5, 2, 0]  C) [0, 2, 5]  D) [5, 3, 1] Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/nsmallest.jpg
- Video: frontend/public/reels/pandas/nsmallest.mp4
