# pandas: describe

## Title (pick one; first = recommended)

1. pandas describe in 60 seconds: 8 stats per column #Shorts  (recommended)
2. pandas describe visualized: where each number comes from #Shorts
3. pandas std vs numpy std: why they differ #Shorts

## Description

```
How df.describe works: for every numeric column it computes count, mean, std, min, the quartiles and max, so four students with three score columns give an 8 by 3 table. Text columns are skipped, and std is the sample standard deviation (ddof=1), unlike numpy's default.

Quiz: df is 4 students: name, math, physics, chem. What is df.describe().shape?
A) (4, 4)  B) (8, 4)  C) (4, 3)  D) (8, 3)
(answer in the video)

Gotcha: std divides by n − 1. df['math'].std() → 11.90: sample std (ddof=1); np.std(df['math']) → 10.30: population (ddof=0).

Try it yourself: https://matrixview-puce.vercel.app/pandas/create-inspect/describe?tab=animate

df.describe()

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas describe, summary statistics, pandas std, standard deviation, ddof, numpy, DataFrame, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: df is 4 students: name, math, physics, chem. What is df.describe().shape? A) (4, 4)  B) (8, 4)  C) (4, 3)  D) (8, 3) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/describe.jpg
- Video: frontend/public/reels/pandas/describe.mp4
