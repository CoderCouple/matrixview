# NumPy: searchsorted

## Title (pick one; first = recommended)

1. np.searchsorted in 60 seconds: where would each value go? #Shorts  (recommended)
2. numpy searchsorted visualized: slots in a sorted array #Shorts
3. np.searchsorted silently fails on unsorted arrays! #Shorts

## Description

```
How np.searchsorted works: for each value in v it finds the slot in the sorted array a where it would be inserted to keep a sorted. With a = [1, 3, 5, 7] and v = [4, 0, 8, 3] the slots are [2, 0, 4, 1]; the output has v's shape. a must already be sorted, and NumPy never checks.

Quiz: a = [1, 3, 5, 7]. What is np.searchsorted(a, 8)?
A) 3  B) 4  C) -1  D) an IndexError
(answer in the video)

Gotcha: a must be sorted. np.searchsorted([5, 1, 3], 2) → 2: meaningless, no error; np.searchsorted([1, 3, 5], 2) → 1: a is sorted.

Try it yourself: https://matrixview-puce.vercel.app/numpy/indexing/searchsorted?tab=animate

np.searchsorted(a, v)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.searchsorted, numpy searchsorted, binary search, insertion index, sorted array, bucketing, numpy tutorial, array shapes, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: a = [1, 3, 5, 7]. What is np.searchsorted(a, 8)? A) 3  B) 4  C) -1  D) an IndexError Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/searchsorted.jpg
- Video: frontend/public/reels/numpy/searchsorted.mp4
