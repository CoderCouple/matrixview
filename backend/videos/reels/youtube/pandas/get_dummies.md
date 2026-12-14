# pandas: get_dummies

## Title (pick one; first = recommended)

1. pandas get_dummies in 60 seconds: one-hot encoding visualized #Shorts  (recommended)
2. pd.get_dummies: how many columns come out? #Shorts
3. pandas get_dummies gives True/False, not 0/1 #Shorts

## Description

```
How pd.get_dummies works: a category column is replaced by one new column per distinct value, with a 1 in the row's own category. The rows never change; the column count grows. By default the dummies are True/False; pass dtype=int for 0 and 1.

Quiz: df has 5 columns; city is Paris, Tokyo or Lima. How many columns does pd.get_dummies(df, columns=['city']) have?
A) 5  B) 8  C) 7  D) 3
(answer in the video)

Gotcha: Default dummies are bool. get_dummies(df, columns=['city']) → city_Paris is bool: True/False; dtype='int' → 0s and 1s instead.

Try it yourself: https://matrixview-puce.vercel.app/pandas/reshape/get_dummies?tab=animate

pd.get_dummies(df, columns=['city'], dtype='int', drop_first=False)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas get_dummies, one-hot encoding, dummy variables, categorical data, feature engineering, machine learning, DataFrame, data analysis, pandas, Python, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: df has 5 columns; city is Paris, Tokyo or Lima. How many columns does pd.get_dummies(df, columns=['city']) have? A) 5  B) 8  C) 7  D) 3 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/get_dummies.jpg
- Video: frontend/public/reels/pandas/get_dummies.mp4
