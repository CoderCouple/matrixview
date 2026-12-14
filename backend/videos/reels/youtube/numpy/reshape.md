# NumPy: reshape

## Title (pick one; first = recommended)

1. np.reshape in 60 seconds: which reshape fails? #Shorts  (recommended)
2. numpy reshape visualized: read in order, cut into new rows #Shorts
3. np.reshape returns a view! Writes reach the original #Shorts

## Description

```
How np.reshape works: it reads the array in row-major order and cuts that strip into the new shape, so a (3, 4) array of 0..11 becomes (2, 6) with rows 0-5 and 6-11. The element count must match, so (5, 2) raises a ValueError, and the result is usually a view that shares memory with the original.

Quiz: x is (3, 4). Which np.reshape(x, shape) fails?
A) (2, 6)  B) (4, -1)  C) (5, 2)  D) (2, 2, 3)
(answer in the video)

Gotcha: It's a view: writes reach x. y = x.reshape(2, 6) → a view: shares x's memory; y[0, 0] = 99 → x[0, 0] is now 99 too; y = x.reshape(2, 6).copy() → independent data.

Try it yourself: https://matrixview-puce.vercel.app/numpy/shape/reshape?tab=animate

np.reshape(x, (2, 6))

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.reshape, numpy reshape, numpy, row-major order, view vs copy, array shapes, -1 in reshape, ValueError, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: x is (3, 4). Which np.reshape(x, shape) fails? A) (2, 6)  B) (4, -1)  C) (5, 2)  D) (2, 2, 3) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/reshape.jpg
- Video: frontend/public/reels/numpy/reshape.mp4
