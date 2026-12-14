# pandas: filter_rows

## Title (pick one; first = recommended)

1. Filter pandas rows in 60 seconds: boolean masks #Shorts  (recommended)
2. pandas boolean indexing visualized: which rows stay? #Shorts
3. pandas filtering: use & not and #Shorts

## Description

```
How df[condition] works: the condition is tested on every row, giving a True/False mask, and only the True rows are kept, with their original index labels. Columns are untouched. Combine conditions with & and parentheses, not Python's and.

Quiz: df has labels 0 to 5 and units 3, 5, 2, 7, 4, 1. What labels does df[df['units'] › 3] have?
A) [0, 1, 2]  B) [1, 3, 4]  C) [1, 2, 3]  D) [3, 4, 5]
(answer in the video)

Gotcha: Use &, not and. df[a › 3 and b ‹ 4] → ValueError: truth value is ambiguous; df[(a › 3) & (b ‹ 4)] → works: one mask, row by row.

Try it yourself: https://matrixview-puce.vercel.app/pandas/select/filter_rows?tab=animate

df[df['units'] › 3.0]

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas filter, boolean indexing, boolean mask, pandas where rows, filter DataFrame, index labels, DataFrame, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: df has labels 0 to 5 and units 3, 5, 2, 7, 4, 1. What labels does df[df['units'] › 3] have? A) [0, 1, 2]  B) [1, 3, 4]  C) [1, 2, 3]  D) [3, 4, 5] Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/filter_rows.jpg
- Video: frontend/public/reels/pandas/filter_rows.mp4
