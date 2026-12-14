# pandas: nlargest

## Title (pick one; first = recommended)

1. pandas nlargest in 60 seconds: top n rows #Shorts  (recommended)
2. pandas nlargest visualized: which labels come back? #Shorts
3. pandas nlargest drops ties silently #Shorts

## Description

```
How df.nlargest works: the n rows with the biggest values in a column are returned, largest first, each whole row with its original label. With ties at the cut, keep='first' drops some silently; keep='all' returns every tied row.

Quiz: df has labels 0 to 5 and units 3, 5, 2, 7, 4, 1. What is list(df.nlargest(3, 'units').index)?
A) [3, 1, 4]  B) [1, 3, 4]  C) [0, 1, 2]  D) [4, 1, 3]
(answer in the video)

Gotcha: Ties get cut silently. df.nlargest(2, 'price') → rows 5, 1: row 2 ties, cut; keep='all' → rows 5, 1, 2: 3 rows for n=2.

Try it yourself: https://matrixview-puce.vercel.app/pandas/select/nlargest?tab=animate

df.nlargest(3, 'units', keep='first')

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas nlargest, top n rows, sort_values, ties, ranking, index labels, DataFrame, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: df has labels 0 to 5 and units 3, 5, 2, 7, 4, 1. What is list(df.nlargest(3, 'units').index)? A) [3, 1, 4]  B) [1, 3, 4]  C) [0, 1, 2]  D) [4, 1, 3] Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/nlargest.jpg
- Video: frontend/public/reels/pandas/nlargest.mp4
