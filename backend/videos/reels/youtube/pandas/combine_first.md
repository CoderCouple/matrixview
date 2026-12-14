# pandas: combine_first

## Title (pick one; first = recommended)

1. pandas combine_first in 60 seconds: patch the holes #Shorts  (recommended)
2. pandas combine_first visualized #Shorts
3. pandas combine_first: order matters #Shorts

## Description

```
How df.combine_first works: the result keeps every value of the calling table and fills only its NaN cells from the other table, aligned by index and column. The shape is the union of both. Swap the order and the other table wins.

Quiz: sales units row 2 is NaN; estimates has 3.0 there. What is out.loc[2, 'units']?
A) NaN  B) 5.0  C) 4.0  D) 3.0
(answer in the video)

Gotcha: The caller wins every conflict. estimates.combine_first(sales) → row 0 units 4.0: estimates win; sales.combine_first(estimates) → row 0 units 3.0: sales win.

Try it yourself: https://matrixview-puce.vercel.app/pandas/combine/combine_first?tab=animate

sales.combine_first(estimates)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas combine_first, fill missing values, NaN, patch data, fillna, align, DataFrame, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: sales units row 2 is NaN; estimates has 3.0 there. What is out.loc[2, 'units']? A) NaN  B) 5.0  C) 4.0  D) 3.0 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/combine_first.jpg
- Video: frontend/public/reels/pandas/combine_first.mp4
