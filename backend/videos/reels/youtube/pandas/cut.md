# pandas: cut

## Title (pick one; first = recommended)

1. pandas cut in 60 seconds: turn numbers into bins #Shorts  (recommended)
2. pandas pd.cut age bands, visualized #Shorts
3. pandas cut: why the lowest value becomes NaN #Shorts

## Description

```
How pd.cut works: each number is placed in the bin whose edges contain it, and the result is an ordered categorical with one label per value. Bins are right-closed by default, so a value equal to the lowest edge becomes NaN unless you pass include_lowest=True.

Quiz: Ages 34, 28, 45, 23, 39, 31. How many fall in (30, 40]?
A) 1  B) 2  C) 4  D) 3
(answer in the video)

Gotcha: The lowest edge is excluded. pd.cut([0, 30], bins) → 0 → NaN, 30 → (0, 30]; include_lowest=True → 0 → (-0.001, 30].

Try it yourself: https://matrixview-puce.vercel.app/pandas/aggregate/cut?tab=animate

pd.cut(s, bins=(0, 30, 40, 100), right=True)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas cut, binning, categorical, age groups, include_lowest, data cleaning, python pandas, data analysis, pandas, DataFrame, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: Ages 34, 28, 45, 23, 39, 31. How many fall in (30, 40]? A) 1  B) 2  C) 4  D) 3 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/cut.jpg
- Video: frontend/public/reels/pandas/cut.mp4
