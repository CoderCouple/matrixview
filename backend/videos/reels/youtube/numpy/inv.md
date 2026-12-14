# NumPy: inv

## Title (pick one; first = recommended)

1. np.linalg.inv in 60 seconds: invert a 2x2 by hand #Shorts  (recommended)
2. Matrix inverse visualized: swap, negate, divide by det #Shorts
3. When np.linalg.inv fails: singular matrices #Shorts

## Description

```
How np.linalg.inv works: for [[4, 7], [2, 6]] the determinant is 10, so swapping the diagonal, negating the rest and dividing by 10 gives [[0.6, -0.7], [-0.2, 0.4]], and multiplying back gives the identity. The input must be square, the shape is unchanged, and a matrix with determinant 0 raises LinAlgError.

Quiz: What is np.linalg.inv([[4, 7], [2, 6]])[0, 1]?
A) 0.143  B) -0.7  C) 0.7  D) -7.0
(answer in the video)

Gotcha: Determinant zero? No inverse. inv([[4, 7], [2, 6]]) → [[0.6, -0.7], [-0.2, 0.4]]; inv([[1, 2], [2, 4]]) → LinAlgError: Singular matrix.

Try it yourself: https://matrixview-puce.vercel.app/numpy/linear-algebra/inv?tab=animate

np.linalg.inv(x)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.linalg.inv, numpy inverse, matrix inverse, determinant, linear algebra, singular matrix, LinAlgError, identity matrix, array shapes, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: What is np.linalg.inv([[4, 7], [2, 6]])[0, 1]? A) 0.143  B) -0.7  C) 0.7  D) -7.0 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/inv.jpg
- Video: frontend/public/reels/numpy/inv.mp4
