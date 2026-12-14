# NumPy: transpose

## Title (pick one; first = recommended)

1. np.transpose in 60 seconds: rows become columns #Shorts  (recommended)
2. numpy.transpose visualized: what the axes list really means #Shorts
3. Why .T does nothing on a 1-D NumPy array #Shorts

## Description

```
How np.transpose works: the axes list says which input axis each output axis comes from, so axes=(1, 0) turns a (2, 3) matrix into (3, 2) and x[i, j] moves to out[j, i]. With no axes, NumPy reverses every axis, so (2, 3, 4) becomes (4, 3, 2); on a 1-D array .T changes nothing.

Quiz: x has shape (2, 3, 4). What is the shape of x.T?
A) (3, 2, 4)  B) (2, 4, 3)  C) (4, 3, 2)  D) (4, 2, 3)
(answer in the video)

Gotcha: .T on 1-D does nothing. v.T → still shape (3,); v[:, np.newaxis] → a column, shape (3, 1).

Try it yourself: https://matrixview-puce.vercel.app/numpy/shape/transpose?tab=animate

np.transpose(x, (1, 0))

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.transpose, numpy transpose, .T, axes, permute, newaxis, array shapes, numpy, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: x has shape (2, 3, 4). What is the shape of x.T? A) (3, 2, 4)  B) (2, 4, 3)  C) (4, 3, 2)  D) (4, 2, 3) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/transpose.jpg
- Video: frontend/public/reels/numpy/transpose.mp4
