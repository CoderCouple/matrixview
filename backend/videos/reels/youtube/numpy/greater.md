# NumPy: greater

## Title (pick one; first = recommended)

1. np.greater in 60 seconds: how many values are › 5? #Shorts  (recommended)
2. NumPy boolean masks visualized: x › 5 #Shorts
3. Why 2 ‹ x ‹ 8 fails on NumPy arrays #Shorts

## Description

```
How np.greater works: every element is compared with the threshold and the result is a boolean mask of the same shape. The comparison is strict, so 5 › 5 is False, and np.sum of the mask counts the Trues. Chained comparisons like 2 ‹ x ‹ 8 raise a ValueError; write (x › 2) & (x ‹ 8).

Quiz: x = np.arange(12).reshape(3, 4). What is np.sum(x › 5)?
A) 5  B) 6  C) 7  D) 51
(answer in the video)

Gotcha: No chained comparisons on arrays. 2 ‹ x ‹ 8 → ValueError: ambiguous; (x › 2) & (x ‹ 8) → a mask with 5 Trues.

Try it yourself: https://matrixview-puce.vercel.app/numpy/elementwise/greater?tab=animate

np.greater(x, 5.0)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.greater, numpy greater, boolean mask, comparison, numpy, bool dtype, array shapes, ValueError, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: x = np.arange(12).reshape(3, 4). What is np.sum(x › 5)? A) 5  B) 6  C) 7  D) 51 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/greater.jpg
- Video: frontend/public/reels/numpy/greater.mp4
