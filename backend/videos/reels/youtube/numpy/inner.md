# NumPy: inner

## Title (pick one; first = recommended)

1. np.inner in 60 seconds: rows dotted with rows #Shorts  (recommended)
2. np.inner vs @: why inner is a @ b.T #Shorts
3. What shape is np.inner of (2, 3) and (4, 3)? #Shorts

## Description

```
How np.inner works: it sums products over the last axis of both arrays, so for matrices every row of a is dotted with every row of b. The last axes must match and are summed away, so (2, 3) inner (4, 3) gives (2, 4), the same as a @ b.T.

Quiz: a is (2, 3), b is (4, 3). What shape is np.inner(a, b)?
A) (3, 3)  B) (2, 4)  C) a ValueError
(answer in the video)

Gotcha: Not a @ b: it's a @ b.T. np.inner(a, b.T) → ValueError: 3 vs 4; np.inner(a, b) → same as a @ b.T.

Try it yourself: https://matrixview-puce.vercel.app/numpy/linear-algebra/inner?tab=animate

np.inner(a, b)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.inner, numpy inner, inner product, dot product, gram matrix, matrix multiplication, array shapes, numpy, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: a is (2, 3), b is (4, 3). What shape is np.inner(a, b)? A) (3, 3)  B) (2, 4)  C) a ValueError Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/inner.jpg
- Video: frontend/public/reels/numpy/inner.mp4
