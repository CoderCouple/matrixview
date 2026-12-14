# pandas: explode

## Title (pick one; first = recommended)

1. pandas explode in 60 seconds: one row per list item #Shorts  (recommended)
2. pandas explode visualized: lists become rows #Shorts
3. pandas explode: empty lists and repeated labels #Shorts

## Description

```
How df.explode works: every element of a list cell gets its own row, with the other columns copied, and an empty list keeps one row with NaN. The exploded rows keep their original index labels, so pass ignore_index=True for a fresh 0 to n index.

Quiz: Tag lists have lengths 1, 2, 3 and 0. How many rows does df.explode('tags') have?
A) 4  B) 6  C) 3  D) 7
(answer in the video)

Gotcha: Index labels repeat. out.loc[2] → 3 rows, all labelled 2; ignore_index=True → fresh labels 0 to 6.

Try it yourself: https://matrixview-puce.vercel.app/pandas/reshape/explode?tab=animate

df.explode('tags', ignore_index=False)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas explode, list column, explode, ignore_index, NaN, pandas index, DataFrame, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: Tag lists have lengths 1, 2, 3 and 0. How many rows does df.explode('tags') have? A) 4  B) 6  C) 3  D) 7 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/explode.jpg
- Video: frontend/public/reels/pandas/explode.mp4
