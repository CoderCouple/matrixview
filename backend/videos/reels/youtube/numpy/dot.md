# NumPy: dot

## Title (pick one; first = recommended)

1. np.dot in 60 seconds: multiply pairwise, then add #Shorts  (recommended)
2. np.dot is not batched matmul: (2,3,4) dot (2,4,3) is 4-D #Shorts
3. What does np.dot return for two vectors? #Shorts

## Description

```
How np.dot works on two vectors: it multiplies them pair by pair and adds the products into a single scalar, so [0, 1, 2, 3] dot four ones is 6.0 with shape (). For stacks of matrices np.dot pairs every matrix with every other, giving (2, 3, 2, 3); use @ for batched matmul.

Quiz: What does np.dot([0, 1, 2, 3], [1, 1, 1, 1]) return?
A) [0, 1, 2, 3]  B) 6.0, a scalar  C) [6.0]
(answer in the video)

Gotcha: np.dot is not batched matmul. np.dot(A, B) → (2,3,4), (2,4,3) → (2,3,2,3); A @ B → (2, 3, 3): batched.

Try it yourself: https://matrixview-puce.vercel.app/numpy/linear-algebra/dot?tab=animate

np.dot(a, b)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.dot, numpy dot, dot product, numpy, matmul, @ operator, linear algebra, array shapes, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: What does np.dot([0, 1, 2, 3], [1, 1, 1, 1]) return? A) [0, 1, 2, 3]  B) 6.0, a scalar  C) [6.0] Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/dot.jpg
- Video: frontend/public/reels/numpy/dot.mp4
