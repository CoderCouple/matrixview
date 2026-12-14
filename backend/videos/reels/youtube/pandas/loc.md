# pandas: loc

## Title (pick one; first = recommended)

1. pandas loc in 60 seconds: label slices include the end #Shorts  (recommended)
2. pandas .loc visualized: rows by label, columns by name #Shorts
3. pandas loc vs iloc: why loc[0] fails #Shorts

## Description

```
How df.loc works: rows are picked by index label and columns by name, and only the cells where they cross are returned. A label slice like 'Ben':'Dev' includes both ends. loc[0] looks for the label 0, not the first row; use iloc for positions.

Quiz: df is indexed Ana, Ben, Chen, Dev. How many rows does df.loc['Ben':'Dev', ['city', 'age']] have?
A) 1  B) 2  C) 4  D) 3
(answer in the video)

Gotcha: loc takes labels, not positions. df.loc[0] → KeyError: 0 is not a label; df.iloc[0] → Ana's row: position 0.

Try it yourself: https://matrixview-puce.vercel.app/pandas/select/loc?tab=animate

df.loc['Ben':'Dev', ['city', 'age']]

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas loc, loc vs iloc, label indexing, select rows, slice DataFrame, index labels, DataFrame, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: df is indexed Ana, Ben, Chen, Dev. How many rows does df.loc['Ben':'Dev', ['city', 'age']] have? A) 1  B) 2  C) 4  D) 3 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/loc.jpg
- Video: frontend/public/reels/pandas/loc.mp4
