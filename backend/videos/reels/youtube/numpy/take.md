# NumPy: take

## Title (pick one; first = recommended)

1. np.take in 60 seconds: pick whole rows by index #Shorts  (recommended)
2. np.take without axis flattens your array! #Shorts
3. numpy.take visualized: why (3, 4) becomes (2, 4) #Shorts

## Description

```
How np.take works: each index copies a whole slice along the chosen axis, in the order listed, so np.take(x, [2, 0], axis=0) on a (3, 4) array gives a (2, 4) result. Leave out axis and x is flattened first, so the indices become flat positions.

Quiz: x is (3, 4). Shape of np.take(x, [2, 0], axis=0)?
A) (2, 4)  B) (3, 2)  C) (2,)  D) (4, 2)
(answer in the video)

Gotcha: No axis? x is flattened. np.take(x, [5, 0]) → [5, 0]: flat positions; np.take(x, [2, 0], axis=0) → rows 2 and 0, shape (2, 4).

Try it yourself: https://matrixview-puce.vercel.app/numpy/indexing/take?tab=animate

np.take(x, indices, axis=0)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.take, numpy take, numpy.take, fancy indexing, index selection, array shapes, axis, numpy, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: x is (3, 4). Shape of np.take(x, [2, 0], axis=0)? A) (2, 4)  B) (3, 2)  C) (2,)  D) (4, 2) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/take.jpg
- Video: frontend/public/reels/numpy/take.mp4
