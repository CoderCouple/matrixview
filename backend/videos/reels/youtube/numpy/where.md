# NumPy: where

## Title (pick one; first = recommended)

1. np.where in 60 seconds: if/else for every element #Shorts  (recommended)
2. numpy.where visualized: True takes x, False takes y #Shorts
3. np.where with one argument returns indices! #Shorts

## Description

```
How np.where works: where cond is True the result takes the value from x, where it is False from y. cond, x and y broadcast together, lined up from the right, so (2, 4), (2, 4) and (4,) give a (2, 4) result.

Quiz: c = [True, False]. What is np.where(c, [1, 2], [8, 9])?
A) [1, 2]  B) [1, 9]  C) [8, 2]
(answer in the video)

Gotcha: One argument? You get indices. np.where(cond, x, y) → values, shape (2, 4); np.where(cond) → a tuple of index arrays.

Try it yourself: https://matrixview-puce.vercel.app/numpy/elementwise/where?tab=animate

np.where(cond, x, y)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.where, numpy where, numpy.where, conditional selection, broadcasting, boolean mask, array shapes, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: c = [True, False]. What is np.where(c, [1, 2], [8, 9])? A) [1, 2]  B) [1, 9]  C) [8, 2] Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/where.jpg
- Video: frontend/public/reels/numpy/where.mp4
