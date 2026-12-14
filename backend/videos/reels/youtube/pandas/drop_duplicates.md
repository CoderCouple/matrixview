# pandas: drop_duplicates

## Title (pick one; first = recommended)

1. pandas drop_duplicates in 60 seconds: how many rows stay? #Shorts  (recommended)
2. pandas drop_duplicates visualized: subset and keep #Shorts
3. pandas drop_duplicates: every column must match #Shorts

## Description

```
How df.drop_duplicates works: a row is dropped when every column matches an earlier row, and the kept rows keep their labels. Pass subset to compare only some columns, and keep=False to drop every copy.

Quiz: Rows 0 and 2 are both Ana, Paris, free. How many rows does df.drop_duplicates() keep?
A) 3  B) 5  C) 4  D) 6
(answer in the video)

Gotcha: subset decides what counts as a copy. df.drop_duplicates('name') → 3 rows: one per name; keep=False → 4 rows: both copies of Ana go.

Try it yourself: https://matrixview-puce.vercel.app/pandas/clean/drop_duplicates?tab=animate

df.drop_duplicates(subset=None, keep='first')

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas drop_duplicates, duplicates, remove duplicates, subset, keep, clean data, DataFrame, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: Rows 0 and 2 are both Ana, Paris, free. How many rows does df.drop_duplicates() keep? A) 3  B) 5  C) 4  D) 6 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/drop_duplicates.jpg
- Video: frontend/public/reels/pandas/drop_duplicates.mp4
