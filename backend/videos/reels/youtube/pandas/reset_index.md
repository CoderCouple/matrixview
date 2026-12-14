# pandas: reset_index

## Title (pick one; first = recommended)

1. pandas reset_index in 60 seconds: labels become a column #Shorts  (recommended)
2. pandas reset_index visualized: one MultiIndex level #Shorts
3. pandas reset_index(drop=True) deletes your labels #Shorts

## Description

```
How df.reset_index works: the chosen index level leaves the row labels and is inserted as the first column, so a frame indexed by city and name becomes indexed by city alone. With drop=True the labels are thrown away instead.

Quiz: df is indexed by (city, name) with columns id, age. Which column is first in df.reset_index(level='name')?
A) id  B) city  C) age  D) name
(answer in the video)

Gotcha: drop=True deletes the labels. df.reset_index(drop=True) → city and name are gone; df.reset_index() → both levels become columns.

Try it yourself: https://matrixview-puce.vercel.app/pandas/reshape/reset_index?tab=animate

df.reset_index(level='name', drop=False)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas reset_index, MultiIndex, pandas index, set_index, drop=True, index level, DataFrame, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: df is indexed by (city, name) with columns id, age. Which column is first in df.reset_index(level='name')? A) id  B) city  C) age  D) name Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/reset_index.jpg
- Video: frontend/public/reels/pandas/reset_index.mp4
