# pandas: notna

## Title (pick one; first = recommended)

1. pandas notna in 60 seconds: a mask of real values #Shorts  (recommended)
2. pandas notna vs isna, visualized #Shorts
3. pandas notna: empty strings are not missing #Shorts

## Description

```
How df.notna works: every cell becomes True if it has a value and False if it is missing, so a six by five table gives a six by five mask, the opposite of isna. Empty strings count as values; replace them with NaN first if they are gaps.

Quiz: df is (6, 5) with 4 NaN cells. What is df.notna().shape?
A) (6, 5)  B) (2, 5)  C) (6,)  D) (4, 5)
(answer in the video)

Gotcha: '' counts as a value. pd.Series(['', None]).notna() → True, False: '' is a value; .replace('', np.nan).notna() → False, False.

Try it yourself: https://matrixview-puce.vercel.app/pandas/clean/notna?tab=animate

df.notna()

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas notna, notnull, isna, missing values, boolean mask, data cleaning, DataFrame, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: df is (6, 5) with 4 NaN cells. What is df.notna().shape? A) (6, 5)  B) (2, 5)  C) (6,)  D) (4, 5) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/notna.jpg
- Video: frontend/public/reels/pandas/notna.mp4
