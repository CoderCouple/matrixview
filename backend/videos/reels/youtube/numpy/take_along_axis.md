# NumPy: take_along_axis

## Title (pick one; first = recommended)

1. np.take_along_axis in 60 seconds: each row picks its own columns #Shorts  (recommended)
2. numpy take_along_axis visualized: NumPy's gather #Shorts
3. take_along_axis with argmax fails? Use keepdims=True #Shorts

## Description

```
How np.take_along_axis works: each row of indices lists which columns to read from the same row of x, so the output always takes the shape of indices. Indices must have as many dims as x, so pass keepdims=True to argmax before using it.

Quiz: x is (4, 10), idx is (4, 3). What shape is np.take_along_axis(x, idx, axis=1)?
A) (4, 10)  B) (4, 3)  C) (4, 4, 3)  D) (12,)
(answer in the video)

Gotcha: argmax needs keepdims=True. np.take_along_axis(x, x.argmax(1), 1) → ValueError: dims differ; x.argmax(1, keepdims=True) → shape (3, 1), works.

Try it yourself: https://matrixview-puce.vercel.app/numpy/indexing/take_along_axis?tab=animate

np.take_along_axis(x, indices, axis=1)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.take_along_axis, take_along_axis, numpy, gather, argmax, argsort, fancy indexing, keepdims, array shapes, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: x is (4, 10), idx is (4, 3). What shape is np.take_along_axis(x, idx, axis=1)? A) (4, 10)  B) (4, 3)  C) (4, 4, 3)  D) (12,) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/take_along_axis.jpg
- Video: frontend/public/reels/numpy/take_along_axis.mp4
