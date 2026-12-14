# NumPy: full_like

## Title (pick one; first = recommended)

1. np.full_like in 60 seconds: why 2.7 becomes 2 #Shorts  (recommended)
2. numpy.full_like visualized: same shape, same dtype, one value #Shorts
3. What is np.full_like(np.arange(3), 2.7)? The dtype trap #Shorts

## Description

```
How np.full_like works: it copies only x's shape and dtype, ignores its values, and fills every cell with the fill value, so a (2, 3) array gives a (2, 3) array of sevens. Because the dtype is copied, an int64 x truncates 2.7 to 2; pass dtype=float to keep the fraction.

Quiz: x = np.arange(3) (int64). What is np.full_like(x, 2.7)?
A) [2.7 2.7 2.7]  B) [2 2 2]  C) [3 3 3]  D) an error
(answer in the video)

Gotcha: Int x truncates the fill. np.full_like(int_x, 2.7) → all 2: still int64; np.full_like(int_x, 2.7, dtype=float) → all 2.7.

Try it yourself: https://matrixview-puce.vercel.app/numpy/creation/full_like?tab=animate

np.full_like(x, 7.0)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.full_like, numpy full_like, np.full, dtype, int64, truncation, array creation, array shapes, numpy, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: x = np.arange(3) (int64). What is np.full_like(x, 2.7)? A) [2.7 2.7 2.7]  B) [2 2 2]  C) [3 3 3]  D) an error Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/full_like.jpg
- Video: frontend/public/reels/numpy/full_like.mp4
