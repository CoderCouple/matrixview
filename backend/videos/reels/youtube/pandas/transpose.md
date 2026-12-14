# pandas: transpose

## Title (pick one; first = recommended)

1. pandas transpose in 60 seconds: rows become columns #Shorts  (recommended)
2. pandas .T visualized: 4×3 becomes 3×4 #Shorts
3. pandas transpose turns mixed columns into object #Shorts

## Description

```
How df.T works: rows and columns swap, so a 4 by 3 frame becomes 3 by 4 and the value at row r, column c moves to row c, column r. If the frame mixes text and numbers, every transposed column becomes object dtype.

Quiz: df has Chen's row: math 85, physics 91, chem 88. In out = df.T, what is out.loc['physics', 'Chen']?
A) 85  B) 88  C) 91  D) 68
(answer in the video)

Gotcha: Mixed types become object. df.reset_index().T → every column is object; df.T → all numbers: stays int64.

Try it yourself: https://matrixview-puce.vercel.app/pandas/reshape/transpose?tab=animate

df.T

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas transpose, df.T, transpose, rows and columns, object dtype, reshape data, DataFrame, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: df has Chen's row: math 85, physics 91, chem 88. In out = df.T, what is out.loc['physics', 'Chen']? A) 85  B) 88  C) 91  D) 68 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/transpose.jpg
- Video: frontend/public/reels/pandas/transpose.mp4
