# NumPy: min

## Title (pick one; first = recommended)

1. np.min in 60 seconds: values only, and which axis disappears #Shorts  (recommended)
2. numpy min visualized: a knock-out for the smallest value #Shorts
3. np.min vs np.minimum: don't mix them up #Shorts

## Description

```
How np.min works: along axis=1 each row of a (2, 4) array shrinks to its smallest value, so [[5, 2, 9, 4], [7, 3, 6, 1]] gives [2, 1] with shape (2,). It returns values only (np.argmin gives positions), with no axis it returns a single scalar of shape (), and np.minimum is the elementwise comparison of two arrays.

Quiz: x has shape (3, 4). What is np.min(x).shape?
A) (3,)  B) (4,)  C) ()  D) (1, 1)
(answer in the video)

Gotcha: np.min(x, y) is not minimum. np.min(x, y) → y is taken as the axis; np.minimum(x, y) → elementwise smaller.

Try it yourself: https://matrixview-puce.vercel.app/numpy/reduction/min?tab=animate

np.min(x, axis=1, keepdims=False)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.min, numpy min, numpy.min, np.minimum, np.argmin, axis, keepdims, reduction, array shapes, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: x has shape (3, 4). What is np.min(x).shape? A) (3,)  B) (4,)  C) ()  D) (1, 1) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/min.jpg
- Video: frontend/public/reels/numpy/min.mp4
