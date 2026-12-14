# NumPy: tensordot

## Title (pick one; first = recommended)

1. np.tensordot in 60 seconds: axes=1 is matmul #Shorts  (recommended)
2. numpy tensordot visualized: a's tail meets b's head #Shorts
3. Why np.tensordot(a, b) fails on matrices: the default axes=2 #Shorts

## Description

```
How np.tensordot works: the last axes of a are matched with the first axes of b, multiplied and summed away; everything else is kept. With axes=1, (2, 3) and (3, 2) give (2, 2), exactly a @ b. The default is axes=2, which fails on these matrices.

Quiz: Which axes makes np.tensordot(a, b, axes=?) equal a @ b?
A) axes=0  B) axes=1  C) axes=2
(answer in the video)

Gotcha: The default is axes=2. np.tensordot(a, b) → axes=2: shape-mismatch error; np.tensordot(a, b, axes=1) → (2, 2), same as a @ b.

Try it yourself: https://matrixview-puce.vercel.app/numpy/linear-algebra/tensordot?tab=animate

np.tensordot(a, b, axes=1)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.tensordot, numpy tensordot, tensor contraction, matmul, matrix multiplication, axes, array shapes, linear algebra, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: Which axes makes np.tensordot(a, b, axes=?) equal a @ b? A) axes=0  B) axes=1  C) axes=2 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/tensordot.jpg
- Video: frontend/public/reels/numpy/tensordot.mp4
