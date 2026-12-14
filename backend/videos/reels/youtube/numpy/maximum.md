# NumPy: maximum

## Title (pick one; first = recommended)

1. np.maximum in 60 seconds: ReLU in one call #Shorts  (recommended)
2. np.maximum vs np.max: compare vs reduce #Shorts
3. np.max(x, y) is a TypeError! Use np.maximum #Shorts

## Description

```
How np.maximum works: it compares two arrays element by element and keeps the larger value, broadcasting like +. A (3, 4) array against a (4,) row of zeros gives a (3, 4) result: negatives become 0, which is ReLU. Don't confuse it with np.max, which reduces and takes axis as its second argument.

Quiz: x has shape (3, 4). Which call returns shape (3, 4)?
A) np.max(x)  B) np.max(x, axis=1)  C) np.maximum(x, 0)
(answer in the video)

Gotcha: np.max is not np.maximum. np.max(x, y) → TypeError: y is the axis; np.maximum(x, y) → elementwise, shape (3, 4).

Try it yourself: https://matrixview-puce.vercel.app/numpy/elementwise/maximum?tab=animate

np.maximum(x, y)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.maximum, numpy maximum, np.max, elementwise maximum, ReLU, broadcasting, numpy ufunc, array shapes, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: x has shape (3, 4). Which call returns shape (3, 4)? A) np.max(x)  B) np.max(x, axis=1)  C) np.maximum(x, 0) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/maximum.jpg
- Video: frontend/public/reels/numpy/maximum.mp4
