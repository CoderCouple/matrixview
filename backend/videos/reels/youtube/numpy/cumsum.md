# NumPy: cumsum

## Title (pick one; first = recommended)

1. np.cumsum in 60 seconds: a running total, visualized #Shorts  (recommended)
2. np.cumsum keeps the shape: (2, 4) in, (2, 4) out #Shorts
3. np.cumsum without axis flattens your array! #Shorts

## Description

```
How np.cumsum works: it walks along an axis keeping a running total, so each output is the sum of everything up to that position. Nothing collapses, so a (2, 4) array gives a (2, 4) result and the last column is each row's sum. Leave out axis and NumPy flattens first, giving shape (8,).

Quiz: x.shape == (2, 4). What is np.cumsum(x).shape (no axis)?
A) (2, 4)  B) (8,)  C) ()  D) (4,)
(answer in the video)

Gotcha: No axis? It flattens first. np.cumsum(x) → flattened: shape (8,); np.cumsum(x, axis=1) → per row: shape (2, 4).

Try it yourself: https://matrixview-puce.vercel.app/numpy/reduction/cumsum?tab=animate

np.cumsum(x, axis=1)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.cumsum, numpy cumsum, cumulative sum, running total, prefix sum, numpy, array shapes, python, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: x.shape == (2, 4). What is np.cumsum(x).shape (no axis)? A) (2, 4)  B) (8,)  C) ()  D) (4,) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/cumsum.jpg
- Video: frontend/public/reels/numpy/cumsum.mp4
