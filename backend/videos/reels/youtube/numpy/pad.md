# NumPy: pad

## Title (pick one; first = recommended)

1. np.pad in 60 seconds: why (8, 28, 28) becomes (12, 32, 32) #Shorts  (recommended)
2. numpy.pad visualized: a ring of zeros, (2, 2) to (4, 4) #Shorts
3. np.pad pads the batch axis too! #Shorts

## Description

```
How np.pad works: it frames an array, and constant mode fills the frame with zeros, so a (2, 2) array padded by 1 becomes (4, 4). A single int pads every axis, including a batch axis; pass ((0, 0), (p, p), (p, p)) to pad only height and width.

Quiz: imgs is (8, 28, 28). What shape is np.pad(imgs, 2)?
A) (8, 32, 32)  B) (12, 32, 32)  C) (8, 30, 30)
(answer in the video)

Gotcha: An int pads every axis. np.pad(imgs, 2) → (12, 32, 32): batch padded too; np.pad(imgs, ((0, 0), (2, 2), (2, 2))) → (8, 32, 32).

Try it yourself: https://matrixview-puce.vercel.app/numpy/shape/pad?tab=animate

np.pad(x, 1, mode='constant')

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.pad, numpy pad, numpy.pad, padding, zero padding, convolution, numpy, array shapes, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: imgs is (8, 28, 28). What shape is np.pad(imgs, 2)? A) (8, 32, 32)  B) (12, 32, 32)  C) (8, 30, 30) Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/pad.jpg
- Video: frontend/public/reels/numpy/pad.mp4
