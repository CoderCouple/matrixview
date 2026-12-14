# NumPy: diff

## Title (pick one; first = recommended)

1. np.diff in 60 seconds: values become steps, (2, 5) to (2, 4) #Shorts  (recommended)
2. np.diff of [3, 7, 4]? Next minus current #Shorts
3. numpy.diff and the uint8 wrap-around trap #Shorts

## Description

```
How np.diff works: each output is the next value minus the current one along the last axis by default, so five values give four steps and a (2, 5) array becomes (2, 4). Watch out for unsigned integers: np.diff of uint8 [5, 3] wraps around to [254].

Quiz: What is np.diff(np.array([3, 7, 4]))?
A) [4, -3]  B) [-4, 3]  C) [3, 4, -3]
(answer in the video)

Gotcha: Unsigned ints wrap around. np.diff(np.uint8([5, 3])) → [254]: wraps around; np.diff(np.int64([5, 3])) → [-2].

Try it yourself: https://matrixview-puce.vercel.app/numpy/reduction/diff?tab=animate

np.diff(x, n=1, axis=-1)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.diff, numpy diff, numpy.diff, differences, discrete derivative, cumsum, array shapes, uint8 overflow, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: What is np.diff(np.array([3, 7, 4]))? A) [4, -3]  B) [-4, 3]  C) [3, 4, -3] Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/diff.jpg
- Video: frontend/public/reels/numpy/diff.mp4
