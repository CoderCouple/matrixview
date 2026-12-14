# NumPy: split

## Title (pick one; first = recommended)

1. np.split in 60 seconds: (4,4) into two (4,2) pieces #Shorts  (recommended)
2. numpy split visualized: equal pieces along an axis #Shorts
3. np.split vs np.array_split: why 6 into 4 fails #Shorts

## Description

```
How np.split works: it cuts an array into equal pieces along an axis and returns them as a list of views. np.split(x, 2, axis=1) turns a (4, 4) array into two (4, 2) pieces. The division must be even; use np.array_split for uneven pieces.

Quiz: x is (4, 4). What is np.split(x, 2, axis=1)?
A) two (2, 4) arrays  B) two (4, 2) arrays  C) one (4, 2) array
(answer in the video)

Gotcha: The cut must be even. np.split(np.arange(6), 4) → ValueError: not equal; np.array_split(np.arange(6), 4) → sizes 2, 2, 1, 1.

Try it yourself: https://matrixview-puce.vercel.app/numpy/shape/split?tab=animate

np.split(x, 2, axis=1)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.split, numpy split, np.array_split, numpy, array shapes, axis, views, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: x is (4, 4). What is np.split(x, 2, axis=1)? A) two (2, 4) arrays  B) two (4, 2) arrays  C) one (4, 2) array Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/split.jpg
- Video: frontend/public/reels/numpy/split.mp4
