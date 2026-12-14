# pandas: isin

## Title (pick one; first = recommended)

1. pandas isin in 60 seconds: filter by a list of values #Shorts  (recommended)
2. pandas isin visualized: how many rows stay? #Shorts
3. pandas isin needs a list, not a string #Shorts

## Description

```
How Series.isin works: each value is checked against a list, giving a True/False mask; indexing the DataFrame with it keeps only the matching rows, with their labels. Pass a list even for one value; a bare string raises TypeError.

Quiz: df has 10 rows: 4 Paris, 3 Tokyo, 3 Lima. How many rows does df[df['city'].isin(['Paris', 'Lima'])] have?
A) 4  B) 3  C) 6  D) 7
(answer in the video)

Gotcha: isin needs a list. df.city.isin('Paris') → TypeError: only list-like; df.city.isin(['Paris']) → works: a one-item list.

Try it yourself: https://matrixview-puce.vercel.app/pandas/select/isin?tab=animate

df[df['city'].isin(['Paris', 'Lima'])]

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas isin, filter rows, boolean mask, SQL IN, pandas filtering, TypeError, DataFrame, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: df has 10 rows: 4 Paris, 3 Tokyo, 3 Lima. How many rows does df[df['city'].isin(['Paris', 'Lima'])] have? A) 4  B) 3  C) 6  D) 7 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/isin.jpg
- Video: frontend/public/reels/pandas/isin.mp4
