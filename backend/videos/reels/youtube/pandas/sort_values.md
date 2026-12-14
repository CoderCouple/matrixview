# pandas: sort_values

## Title (pick one; first = recommended)

1. pandas sort_values in 60 seconds: labels travel with rows #Shorts  (recommended)
2. pandas sort_values visualized #Shorts
3. After sorting, loc[0] is not the first row #Shorts

## Description

```
How df.sort_values works: rows are reordered by the values in a column, and each row moves whole, keeping its index label. The shape never changes. After sorting, .loc[0] is still the row labelled 0; use .iloc[0] for the first position.

Quiz: df has labels 0 to 5 and units 3, 5, 2, 7, 4, 1. After out = df.sort_values('units'), what is out.index[0]?
A) 0  B) 1  C) 5  D) an error
(answer in the video)

Gotcha: loc is a label, not a position. out.loc[0, 'units'] → 3: the row labelled 0; out.iloc[0]['units'] → 1: the first row after sorting.

Try it yourself: https://matrixview-puce.vercel.app/pandas/transform/sort_values?tab=animate

df.sort_values('units', ascending=True)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas sort_values, sort DataFrame, loc vs iloc, index labels, ascending, DataFrame, data analysis, pandas tutorial, pandas, Python, machine learning, MatrixView, visualization
```

## Pinned comment

```
Quiz time: df has labels 0 to 5 and units 3, 5, 2, 7, 4, 1. After out = df.sort_values('units'), what is out.index[0]? A) 0  B) 1  C) 5  D) an error Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/sort_values.jpg
- Video: frontend/public/reels/pandas/sort_values.mp4
