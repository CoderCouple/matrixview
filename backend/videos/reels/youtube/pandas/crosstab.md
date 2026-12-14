# pandas: crosstab

## Title (pick one; first = recommended)

1. pandas crosstab in 60 seconds: count pairs in a grid #Shorts  (recommended)
2. pandas crosstab visualized #Shorts
3. pandas crosstab: values needs aggfunc #Shorts

## Description

```
How pd.crosstab works: one key becomes the rows, the other the columns, and each cell counts the rows with that pair. Ten sales give a three by three grid where Paris/tea is 2. To sum a column instead, pass values together with aggfunc.

Quiz: What is pd.crosstab(df['city'], df['product']).loc['Paris', 'tea']?
A) 1  B) 2  C) 8  D) 3
(answer in the video)

Gotcha: crosstab counts unless you aggregate. values=df['units'] → ValueError without aggfunc; aggfunc='sum' → Paris/tea: 3 + 5 = 8.

Try it yourself: https://matrixview-puce.vercel.app/pandas/aggregate/crosstab?tab=animate

pd.crosstab(df['city'], df['product'], margins=False)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas crosstab, crosstab, contingency table, frequency table, pivot table, aggfunc, DataFrame, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: What is pd.crosstab(df['city'], df['product']).loc['Paris', 'tea']? A) 1  B) 2  C) 8  D) 3 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/crosstab.jpg
- Video: frontend/public/reels/pandas/crosstab.mp4
