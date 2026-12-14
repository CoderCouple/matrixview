# NumPy: mean

## Title (pick one; first = recommended)

1. np.mean in 60 seconds: what does axis=1 average? #Shorts  (recommended)
2. numpy.mean visualized: add each row, divide by n #Shorts
3. Why x - x.mean(axis=1) fails: use keepdims=True #Shorts

## Description

```
How np.mean works along an axis: with axis=1 each row of a (2, 3) array is added up and divided by 3, so [[0, 1, 2], [3, 4, 5]] gives [1., 4.]. The averaged axis disappears unless you pass keepdims=True, which you need to center rows with x - x.mean(axis=1, keepdims=True).

Quiz: x is (2, 3). Shape of np.mean(x, axis=1)?
A) (3,)  B) (2,)  C) (2, 3)  D) ()
(answer in the video)

Gotcha: Centering rows? Use keepdims. x - x.mean(axis=1) → (3, 4) - (3,): broadcast error; x - x.mean(axis=1, keepdims=True) → (3, 4) - (3, 1): works.

Try it yourself: https://matrixview-puce.vercel.app/numpy/reduction/mean?tab=animate

np.mean(x, axis=1, keepdims=False)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.mean, numpy mean, numpy.mean, average, axis, keepdims, reduction, broadcasting, array shapes, numpy, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: x is (2, 3). Shape of np.mean(x, axis=1)? A) (3,)  B) (2,)  C) (2, 3)  D) () Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/mean.jpg
- Video: frontend/public/reels/numpy/mean.mp4
