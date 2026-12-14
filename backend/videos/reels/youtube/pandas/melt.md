# pandas: melt

## Title (pick one; first = recommended)

1. pandas melt in 60 seconds: wide to long #Shorts  (recommended)
2. pandas melt visualized: 4×4 becomes 12×3 #Shorts
3. pandas melt: why you need id_vars #Shorts

## Description

```
How df.melt works: every value column becomes a block of rows, with the id columns copied and the old column name written into a new column. A (4, 4) score table melts into (12, 3), one row per (name, subject). Without id_vars the name column is melted too.

Quiz: df has 4 rows: name, math, physics, chem. How many rows does df.melt(id_vars='name') have?
A) 12  B) 4  C) 16  D) 3
(answer in the video)

Gotcha: Forget id_vars, lose the names. df.melt() → (16, 2): name melted like a score; df.melt(id_vars='name') → (12, 3): one row per (name, subject).

Try it yourself: https://matrixview-puce.vercel.app/pandas/reshape/melt?tab=animate

df.melt(id_vars='name', var_name='subject', value_name='score')

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas melt, wide to long, unpivot, id_vars, reshape data, tidy data, DataFrame, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: df has 4 rows: name, math, physics, chem. How many rows does df.melt(id_vars='name') have? A) 12  B) 4  C) 16  D) 3 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/melt.jpg
- Video: frontend/public/reels/pandas/melt.mp4
