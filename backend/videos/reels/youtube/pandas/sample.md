# pandas: sample

## Title (pick one; first = recommended)

1. pandas sample in 60 seconds: random rows, same shape #Shorts  (recommended)
2. pandas sample visualized: random_state and replace #Shorts
3. pandas sample: n bigger than the frame raises #Shorts

## Description

```
How df.sample works: it draws n whole rows at random, keeping their index labels and every column, and random_state makes the draw repeatable. Asking for more rows than the frame has raises ValueError unless you pass replace=True.

Quiz: df is (6, 5). What is df.sample(n=3, random_state=0).shape?
A) (6, 5)  B) (3, 3)  C) (6, 3)  D) (3, 5)
(answer in the video)

Gotcha: n bigger than len(df) raises. df.sample(n=10) → ValueError: larger than population; df.sample(n=10, replace=True) → 10 rows, some repeated.

Try it yourself: https://matrixview-puce.vercel.app/pandas/create-inspect/sample?tab=animate

df.sample(n=3, random_state=0, replace=False)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas sample, random sample, random_state, replace, ValueError, pandas rows, DataFrame, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: df is (6, 5). What is df.sample(n=3, random_state=0).shape? A) (6, 5)  B) (3, 3)  C) (6, 3)  D) (3, 5) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/sample.jpg
- Video: frontend/public/reels/pandas/sample.mp4
