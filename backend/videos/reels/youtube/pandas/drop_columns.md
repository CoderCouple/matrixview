# pandas: drop_columns

## Title (pick one; first = recommended)

1. pandas drop columns in 60 seconds: what's the shape? #Shorts  (recommended)
2. pandas df.drop visualized: columns vs rows #Shorts
3. pandas drop: why you get a KeyError #Shorts

## Description

```
How df.drop(columns=...) works: the named columns are removed and every row is kept, so the shape loses columns only. Without columns= (or axis=1), drop looks for row labels and raises a KeyError.

Quiz: df is (4, 5). What is df.drop(columns=['date', 'price']).shape?
A) (4, 3)  B) (2, 5)  C) (4, 2)  D) (4, 5)
(answer in the video)

Gotcha: drop removes rows by default. df.drop(['date', 'price']) → KeyError: looks for row labels; df.drop(columns=['date', 'price']) → drops the two columns.

Try it yourself: https://matrixview-puce.vercel.app/pandas/clean/drop_columns?tab=animate

df.drop(columns=['date', 'price'])

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas drop, drop columns, KeyError, axis, select columns, clean data, DataFrame, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: df is (4, 5). What is df.drop(columns=['date', 'price']).shape? A) (4, 3)  B) (2, 5)  C) (4, 2)  D) (4, 5) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/drop_columns.jpg
- Video: frontend/public/reels/pandas/drop_columns.mp4
