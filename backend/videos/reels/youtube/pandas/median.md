# pandas: median

## Title (pick one; first = recommended)

1. pandas median in 60 seconds: the middle of four values #Shorts  (recommended)
2. pandas median vs mean, visualized #Shorts
3. Why pandas median returns a value not in your data #Shorts

## Description

```
How df.median works: each column is sorted and the middle value kept; with an even count, the two middle values are averaged. Math scores 64, 72, 85, 90 give 78.5, which no student scored. Use quantile with interpolation='lower' for a real value.

Quiz: Math scores 90, 72, 85, 64. What is df.median()['math']?
A) 85  B) 77.75  C) 78.5  D) 72
(answer in the video)

Gotcha: Even count → average of two middles. df['math'].median() → 78.5: nobody scored that; quantile(.5,interpolation='lower') → 72: a real score.

Try it yourself: https://matrixview-puce.vercel.app/pandas/aggregate/median?tab=animate

df.median(axis='index')

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas median, median, quantile, statistics, aggregation, DataFrame, python pandas, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: Math scores 90, 72, 85, 64. What is df.median()['math']? A) 85  B) 77.75  C) 78.5  D) 72 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/median.jpg
- Video: frontend/public/reels/pandas/median.mp4
