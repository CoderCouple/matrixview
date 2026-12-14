# NumPy: tile

## Title (pick one; first = recommended)

1. np.tile in 60 seconds: [1, 2] becomes [1, 2, 1, 2] #Shorts  (recommended)
2. np.tile vs np.repeat: whole block or each element? #Shorts
3. numpy.tile visualized: copies laid like floor tiles #Shorts

## Description

```
How np.tile works: it treats x as one block and lays whole copies side by side, reps times along each axis. np.tile(x, (2, 2)) turns a (2, 2) array into (4, 4). It is torch's x.repeat, while np.repeat copies each element in place.

Quiz: What is np.tile([1, 2], 2)?
A) [1, 1, 2, 2]  B) [1, 2, 1, 2]  C) [[1, 2], [1, 2]]
(answer in the video)

Gotcha: np.repeat repeats each element. np.tile([1, 2], 2) → [1, 2, 1, 2]: the whole block; np.repeat([1, 2], 2) → [1, 1, 2, 2]: each element.

Try it yourself: https://matrixview-puce.vercel.app/numpy/shape/tile?tab=animate

np.tile(x, (2, 2))

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.tile, numpy tile, np.repeat, torch repeat, array shapes, copy, numpy, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: What is np.tile([1, 2], 2)? A) [1, 1, 2, 2]  B) [1, 2, 1, 2]  C) [[1, 2], [1, 2]] Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/tile.jpg
- Video: frontend/public/reels/numpy/tile.mp4
