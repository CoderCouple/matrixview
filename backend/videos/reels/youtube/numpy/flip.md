# NumPy: flip

## Title (pick one; first = recommended)

1. np.flip in 60 seconds: axis=1 mirrors every row #Shorts  (recommended)
2. numpy.flip visualized: axis 0 vs axis 1 vs no axis #Shorts
3. What is np.flip(x, axis=1)[0]? numpy flip explained #Shorts

## Description

```
How np.flip works: it reverses the order of elements along an axis, so axis=1 reads every row right to left and axis=0 turns the rows upside down. The shape never changes, (3, 4) stays (3, 4), and NumPy returns a view rather than a copy. With no axis, every axis is flipped at once.

Quiz: If x = np.arange(12).reshape(3, 4), what is np.flip(x, axis=1)[0]?
A) [0 1 2 3]  B) [3 2 1 0]  C) [8 9 10 11]  D) [11 10 9 8]
(answer in the video)

Gotcha: No axis flips every axis. np.flip(x) → flips both axes: a 180° turn; np.flip(x, axis=1) → mirrors each row.

Try it yourself: https://matrixview-puce.vercel.app/numpy/shape/flip?tab=animate

np.flip(x, axis=1)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.flip, numpy flip, numpy.flip, reverse array, axis, fliplr, flipud, array view, array shapes, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: If x = np.arange(12).reshape(3, 4), what is np.flip(x, axis=1)[0]? A) [0 1 2 3]  B) [3 2 1 0]  C) [8 9 10 11]  D) [11 10 9 8] Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/flip.jpg
- Video: frontend/public/reels/numpy/flip.mp4
