# NumPy: argsort

## Title (pick one; first = recommended)

1. np.argsort in 60 seconds: positions, not values #Shorts  (recommended)
2. numpy.argsort visualized: the order that sorts each row #Shorts
3. What is np.argsort([4, 1, 3])? Not what you think #Shorts

## Description

```
How np.argsort works: it returns the positions that would sort each row, not the sorted values, so [4, 1, 3] gives [1, 2, 0]. The output keeps the input's shape, (2, 3) stays (2, 3), but holds integers; apply it to every row with np.take_along_axis.

Quiz: What is np.argsort([4, 1, 3])?
A) [1, 3, 4]  B) [1, 2, 0]  C) [2, 0, 1]
(answer in the video)

Gotcha: Apply it with take_along_axis. x[idx] → indices read as rows: error; np.take_along_axis(x, idx, axis=1) → each row sorted.

Try it yourself: https://matrixview-puce.vercel.app/numpy/indexing/argsort?tab=animate

np.argsort(x, axis=-1, kind='stable')

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.argsort, numpy argsort, numpy.argsort, sorting, take_along_axis, indices, array shapes, numpy, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: What is np.argsort([4, 1, 3])? A) [1, 3, 4]  B) [1, 2, 0]  C) [2, 0, 1] Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/argsort.jpg
- Video: frontend/public/reels/numpy/argsort.mp4
