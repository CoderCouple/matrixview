# pandas: pivot_table

## Title (pick one; first = recommended)

1. pandas pivot_table in 60 seconds: where does each value land? #Shorts  (recommended)
2. pandas pivot_table visualized: city × product #Shorts
3. pivot_table's default aggfunc is mean, not sum #Shorts

## Description

```
How df.pivot_table works: one row per value of the index column, one column per value of the columns column, and each cell aggregates the values of the rows with that pair of keys. Pairs with no rows are NaN. The default aggfunc is mean, so pass aggfunc='sum' for totals.

Quiz: Lima only sold tea. In df.pivot_table(index='city', columns='product', values='units', aggfunc='sum'), what is at (Lima, cake)?
A) 0  B) 7  C) an error  D) NaN
(answer in the video)

Gotcha: The default aggfunc is mean. df.pivot_table(...) → no aggfunc: each cell is a mean; aggfunc='sum' → each cell is a total.

Try it yourself: https://matrixview-puce.vercel.app/pandas/reshape/pivot_table?tab=animate

df.pivot_table(index='city', columns='product', values='units', aggfunc='sum')

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas pivot_table, pivot table, pandas pivot, aggfunc, reshape data, NaN, DataFrame, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: Lima only sold tea. In df.pivot_table(index='city', columns='product', values='units', aggfunc='sum'), what is at (Lima, cake)? A) 0  B) 7  C) an error  D) NaN Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/pivot_table.jpg
- Video: frontend/public/reels/pandas/pivot_table.mp4
