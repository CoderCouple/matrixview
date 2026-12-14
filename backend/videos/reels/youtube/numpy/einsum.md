# NumPy: einsum

## Title (pick one; first = recommended)

1. np.einsum in 60 seconds: which letters get summed? #Shorts  (recommended)
2. numpy einsum 'ij,jk→ik' visualized: matmul with letters #Shorts
3. What shape does np.einsum('ij,jk→ik') give? #Shorts

## Description

```
How np.einsum works: every letter names an axis, letters after the arrow survive in order, and letters that appear only on the left are summed away. 'ij,jk→ik' with (2, 3) and (3, 2) arrays is a matrix product with shape (2, 2). The subscripts string must come first.

Quiz: a is (2, 3), b is (3, 2). Shape of np.einsum('ij,jk→ik', a, b)?
A) (2, 3)  B) (2, 2)  C) (3, 3)  D) (2, 3, 2)
(answer in the video)

Gotcha: The subscripts string comes first. np.einsum(a, b, 'ij,jk→ik') → TypeError; np.einsum('ij,jk→ik', a, b) → shape (2, 2).

Try it yourself: https://matrixview-puce.vercel.app/numpy/linear-algebra/einsum?tab=animate

np.einsum('ij,jk→ik', a, b)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.einsum, numpy einsum, einstein summation, numpy, matrix multiplication, array shapes, subscripts, linear algebra, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: a is (2, 3), b is (3, 2). Shape of np.einsum('ij,jk→ik', a, b)? A) (2, 3)  B) (2, 2)  C) (3, 3)  D) (2, 3, 2) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/einsum.jpg
- Video: frontend/public/reels/numpy/einsum.mp4
