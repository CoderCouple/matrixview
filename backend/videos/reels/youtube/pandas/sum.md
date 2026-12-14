# pandas: sum

## Title (pick one; first = recommended)

1. pandas sum in 60 seconds: which way does axis go? #Shorts  (recommended)
2. pandas df.sum(axis) visualized #Shorts
3. Why pandas sums an empty column to 0 (min_count) #Shorts

## Description

```
How df.sum works: with axis='index' each column's values are added down the rows, so a four by three score table becomes three totals, one per subject. A column with no values sums to 0; pass min_count=1 to get NaN instead.

Quiz: 4 students, 3 subjects. What is df.sum()['math']?
A) 247  B) 302  C) 311  D) 77.75
(answer in the video)

Gotcha: An empty sum is 0, not NaN. pd.Series([np.nan]).sum() → 0.0: looks like real data; .sum(min_count=1) → NaN when nothing was added.

Try it yourself: https://matrixview-puce.vercel.app/pandas/aggregate/sum?tab=animate

df.sum(axis='index')

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas sum, axis, min_count, aggregation, NaN, DataFrame, python pandas, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: 4 students, 3 subjects. What is df.sum()['math']? A) 247  B) 302  C) 311  D) 77.75 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/sum.jpg
- Video: frontend/public/reels/pandas/sum.mp4
