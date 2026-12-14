# pandas: unstack

## Title (pick one; first = recommended)

1. pandas unstack in 60 seconds: tall to wide #Shorts  (recommended)
2. pandas unstack visualized: an index level becomes columns #Shorts
3. pandas unstack: missing pairs turn ints into floats #Shorts

## Description

```
How s.unstack works: one index level moves up to become the column headers, and each value lands in the cell of its remaining row key and its new column key, so six scores become a 2 by 3 table. Missing pairs become NaN, which turns integer columns into floats.

Quiz: s has 6 scores indexed by (name, subject): 2 names, 3 subjects. What is s.unstack(level='subject').shape?
A) (2, 3)  B) (3, 2)  C) (6, 1)  D) (1, 6)
(answer in the video)

Gotcha: A missing pair makes NaN. s.drop(('Ben', 'math')) → drop one pair, then unstack; .unstack('subject') → (Ben, math) is NaN, floats.

Try it yourself: https://matrixview-puce.vercel.app/pandas/reshape/unstack?tab=animate

s.unstack(level='subject')

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas unstack, pandas stack, MultiIndex, reshape data, long to wide, NaN, pandas Series, data analysis, pandas, DataFrame, Python, machine learning, MatrixView, visualization, pandas tutorial
```

## Pinned comment

```
Quiz time: s has 6 scores indexed by (name, subject): 2 names, 3 subjects. What is s.unstack(level='subject').shape? A) (2, 3)  B) (3, 2)  C) (6, 1)  D) (1, 6) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/unstack.jpg
- Video: frontend/public/reels/pandas/unstack.mp4
