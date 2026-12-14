# NumPy: sum

## Title (pick one; first = recommended)

1. np.sum in 60 seconds: does axis=1 sum rows or columns? #Shorts  (recommended)
2. numpy sum visualized: which axis disappears? #Shorts
3. Python sum() vs np.sum() on a 2-D array #Shorts

## Description

```
How np.sum works along an axis: with axis=1 each row of a (2, 3) array collapses into one total, so the result is [3, 12] with shape (2,). The summed axis disappears unless you pass keepdims=True, and Python's built-in sum only adds the rows together.

Quiz: x = np.arange(6.).reshape(2, 3). What is np.sum(x, axis=1)?
A) [3, 5, 7]  B) [3, 12]  C) 15  D) [[3], [12]]
(answer in the video)

Gotcha: Built-in sum adds rows. sum(x) → [3. 5. 7.]: rows added; np.sum(x) → np.float64(15.0): everything.

Try it yourself: https://matrixview-puce.vercel.app/numpy/reduction/sum?tab=animate

np.sum(x, axis=1, keepdims=False)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.sum, numpy sum, numpy.sum, axis, keepdims, reduction, array shapes, python sum, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: x = np.arange(6.).reshape(2, 3). What is np.sum(x, axis=1)? A) [3, 5, 7]  B) [3, 12]  C) 15  D) [[3], [12]] Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/sum.jpg
- Video: frontend/public/reels/numpy/sum.mp4
