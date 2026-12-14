# NumPy: swapaxes

## Title (pick one; first = recommended)

1. np.swapaxes in 60 seconds: two axes trade places #Shorts  (recommended)
2. numpy.swapaxes visualized: (3, 4) becomes (4, 3) #Shorts
3. swapaxes vs reshape: same shape, different values #Shorts

## Description

```
How np.swapaxes works: the two chosen axes trade places, so x[j, i] moves to out[i, j] and a (3, 4) array becomes (4, 3). Nothing is copied; the result is a view, and unlike reshape it keeps each column together.

Quiz: What shape does np.swapaxes(x, 0, 1) give for a (3, 4) x?
A) (3, 4)  B) (4, 3)  C) (12,)  D) an error
(answer in the video)

Gotcha: Same shape, different values. x.reshape(4, 3)[0] → [0, 1, 2]; np.swapaxes(x, 0, 1)[0] → [0, 4, 8].

Try it yourself: https://matrixview-puce.vercel.app/numpy/shape/swapaxes?tab=animate

np.swapaxes(x, 0, 1)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.swapaxes, numpy swapaxes, numpy.swapaxes, transpose, swapaxes vs reshape, array view, array shapes, numpy, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: What shape does np.swapaxes(x, 0, 1) give for a (3, 4) x? A) (3, 4)  B) (4, 3)  C) (12,)  D) an error Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/swapaxes.jpg
- Video: frontend/public/reels/numpy/swapaxes.mp4
