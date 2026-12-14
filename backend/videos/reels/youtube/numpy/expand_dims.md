# NumPy: expand_dims

## Title (pick one; first = recommended)

1. np.expand_dims in 60 seconds: (4,) to (1, 4) #Shorts  (recommended)
2. expand_dims axis 0 vs axis 1: row or column? #Shorts
3. np.newaxis vs np.expand_dims explained #Shorts

## Description

```
How np.expand_dims works: it inserts a new axis of size one at position axis without changing any values. A (4,) vector becomes a (1, 4) row with axis=0 or a (4, 1) column with axis=1, the same as x[np.newaxis, :] and x[:, np.newaxis], and the result is a view.

Quiz: x has shape (4,). What is np.expand_dims(x, 1).shape?
A) (1, 4)  B) (4, 1)  C) (4,)
(answer in the video)

Gotcha: np.newaxis does the same. x[np.newaxis, :] → shape (1, 4), like axis 0; x[:, np.newaxis] → shape (4, 1), like axis 1.

Try it yourself: https://matrixview-puce.vercel.app/numpy/shape/expand_dims?tab=animate

np.expand_dims(x, 0)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.expand_dims, expand_dims, np.newaxis, numpy, add dimension, broadcasting, array shapes, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: x has shape (4,). What is np.expand_dims(x, 1).shape? A) (1, 4)  B) (4, 1)  C) (4,) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/expand_dims.jpg
- Video: frontend/public/reels/numpy/expand_dims.mp4
