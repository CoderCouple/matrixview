# NumPy: max

## Title (pick one; first = recommended)

1. np.max in 60 seconds: why (2, 4) with axis=1 gives (2,) #Shorts  (recommended)
2. numpy max visualized: a knock-out along each row #Shorts
3. np.max returns values only, not indices! #Shorts

## Description

```
How np.max works: along the chosen axis every row (or column) holds a knock-out and only the winning value is kept. Reducing axis 1 of a (2, 4) array removes that axis, giving shape (2,), or (2, 1) with keepdims=True. Unlike torch.max with a dim, it returns values only; use np.argmax for positions.

Quiz: What shape is np.max(x, axis=1) for a (2, 4) x?
A) shape (2,)  B) shape (4,)  C) a (values, indices) pair
(answer in the video)

Gotcha: Values only, no indices. vals, idx = np.max(x, axis=1) → silently 7 and 8; np.argmax(x, axis=1) → positions [1 2].

Try it yourself: https://matrixview-puce.vercel.app/numpy/reduction/max?tab=animate

np.max(x, axis=1, keepdims=False)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.max, numpy max, numpy.max, np.argmax, axis, keepdims, reduction, array shapes, torch.max vs np.max, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: What shape is np.max(x, axis=1) for a (2, 4) x? A) shape (2,)  B) shape (4,)  C) a (values, indices) pair Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/max.jpg
- Video: frontend/public/reels/numpy/max.mp4
