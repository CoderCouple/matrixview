# pandas: swaplevel

## Title (pick one; first = recommended)

1. pandas swaplevel in 60 seconds: flip a MultiIndex #Shorts  (recommended)
2. pandas swaplevel visualized: which label comes first? #Shorts
3. pandas swaplevel doesn't sort: chain sort_index #Shorts

## Description

```
How swaplevel works: the two levels of a MultiIndex trade places, and every value moves with its label pair. Nothing is added or lost. swaplevel alone keeps the old order, so chain sort_index to group the new outer level.

Quiz: s is indexed by (name, subject). What is s.swaplevel().sort_index(level='subject').index[0]?
A) ('Ana', 'chem')  B) ('chem', 'Ana')  C) ('math', 'Ana')  D) ('chem', 'Ben')
(answer in the video)

Gotcha: swaplevel doesn't sort. s.swaplevel() → chem, math, physics, chem, …; s.swaplevel().sort_index() → chem, chem, math, math, ….

Try it yourself: https://matrixview-puce.vercel.app/pandas/reshape/swaplevel?tab=animate

s.swaplevel().sort_index(level='subject')

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas swaplevel, MultiIndex, hierarchical index, sort_index, index levels, pandas Series, DataFrame, data analysis, pandas, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: s is indexed by (name, subject). What is s.swaplevel().sort_index(level='subject').index[0]? A) ('Ana', 'chem')  B) ('chem', 'Ana')  C) ('math', 'Ana')  D) ('chem', 'Ben') Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/swaplevel.jpg
- Video: frontend/public/reels/pandas/swaplevel.mp4
