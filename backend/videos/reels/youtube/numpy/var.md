# NumPy: var

## Title (pick one; first = recommended)

1. np.var in 60 seconds: double the data, 4x the variance #Shorts  (recommended)
2. numpy.var visualized: average squared distance from the mean #Shorts
3. np.var vs torch.var: why the numbers differ (ddof) #Shorts

## Description

```
How np.var works: for each row it finds the mean, squares every value's distance from it, and averages the squares, so doubling the data multiplies the variance by 4. The reduced axis disappears: (2, 4) with axis=1 gives (2,). np.var divides by n by default; pass ddof=1 to match torch.var.

Quiz: Row 1 is row 0 times 2. Its np.var is…
A) the same  B) 2 times bigger  C) 4 times bigger
(answer in the video)

Gotcha: Match torch.var? Pass ddof=1. np.var(x, axis=1) → [1, 4]: divides by n; np.var(x, axis=1, ddof=1) → [1.33, 5.33]: like torch.var.

Try it yourself: https://matrixview-puce.vercel.app/numpy/reduction/var?tab=animate

np.var(x, axis=1, ddof=0)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.var, numpy var, variance, ddof, torch.var, standard deviation, statistics, array shapes, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: Row 1 is row 0 times 2. Its np.var is… A) the same  B) 2 times bigger  C) 4 times bigger Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/var.jpg
- Video: frontend/public/reels/numpy/var.mp4
