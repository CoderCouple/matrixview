# pandas: fillna

## Title (pick one; first = recommended)

1. pandas fillna in 60 seconds: fill the holes, keep the shape #Shorts  (recommended)
2. pandas fillna vs dropna visualized #Shorts
3. Why NaN turns pandas ints into floats #Shorts

## Description

```
How df.fillna works: every missing cell (NaN, None, NaT) is replaced by the value you pass, and every other cell is copied unchanged, so the shape stays the same. A missing value had already made an integer column float; cast it back with astype after filling.

Quiz: df is (6, 5) with two NaN cells. What is df.fillna(0.0).shape?
A) (4, 5)  B) (6, 4)  C) (5, 5)  D) (6, 5)
(answer in the video)

Gotcha: NaN makes ints into floats. df.fillna(0)['units'] → float64: still floats; .astype({'units': int}) → units is int64 again.

Try it yourself: https://matrixview-puce.vercel.app/pandas/clean/fillna?tab=animate

df.fillna(0.0)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas fillna, missing values, NaN, dropna, astype, clean data, DataFrame, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: df is (6, 5) with two NaN cells. What is df.fillna(0.0).shape? A) (4, 5)  B) (6, 4)  C) (5, 5)  D) (6, 5) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/fillna.jpg
- Video: frontend/public/reels/pandas/fillna.mp4
