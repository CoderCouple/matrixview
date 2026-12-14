# pandas: Series

## Title (pick one; first = recommended)

1. pandas Series in 60 seconds: labels vs positions #Shorts  (recommended)
2. pandas Series visualized: values with an index #Shorts
3. Why s[2] raises KeyError in pandas 3 #Shorts

## Description

```
How pd.Series works: a one-dimensional array of values where every value carries an index label. Labels and positions are different things, so use iloc for positions and loc for labels; in pandas 3, s[2] on a text index raises KeyError.

Quiz: s = pd.Series([3, 5, 2, 7], index=['Paris', 'Tokyo', 'Lima', 'Oslo']). What is s.iloc[2]?
A) 2  B) 5  C) 'Lima'  D) KeyError
(answer in the video)

Gotcha: s[2] is a label lookup now. s[2] → KeyError: no label 2; s.iloc[2] → 2: the value at position 2.

Try it yourself: https://matrixview-puce.vercel.app/pandas/create-inspect/Series?tab=animate

pd.Series([3, 5, 2, 7], index=['Paris', 'Tokyo', 'Lima', 'Oslo'], dtype='int64')

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas Series, pd.Series, pandas index, iloc, loc, KeyError, pandas 3, data analysis, pandas, DataFrame, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: s = pd.Series([3, 5, 2, 7], index=['Paris', 'Tokyo', 'Lima', 'Oslo']). What is s.iloc[2]? A) 2  B) 5  C) 'Lima'  D) KeyError Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/Series.jpg
- Video: frontend/public/reels/pandas/Series.mp4
