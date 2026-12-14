# NumPy: std

## Title (pick one; first = recommended)

1. np.std in 60 seconds: double the data, double the spread #Shorts  (recommended)
2. numpy.std visualized: square root of the average squared distance #Shorts
3. np.std vs torch.std: why the numbers differ (ddof) #Shorts

## Description

```
How np.std works: for each row it finds the mean, averages the squared distances from it, and takes the square root, so [1, 3, 1, 3] gives 1 and [2, 6, 2, 6] gives 2. The reduced axis disappears: (2, 4) with axis=1 gives (2,). np.std divides by n by default; pass ddof=1 to match torch.std.

Quiz: Row 1 is row 0 times 2. Its np.std is…
A) the same  B) 2 times bigger  C) 4 times bigger
(answer in the video)

Gotcha: Match torch.std? Pass ddof=1. np.std(x, axis=1) → [1, 2]: divides by n; np.std(x, axis=1, ddof=1) → [1.15, 2.31]: like torch.std.

Try it yourself: https://matrixview-puce.vercel.app/numpy/reduction/std?tab=animate

np.std(x, axis=1, ddof=0)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.std, numpy std, standard deviation, ddof, torch.std, variance, statistics, array shapes, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: Row 1 is row 0 times 2. Its np.std is… A) the same  B) 2 times bigger  C) 4 times bigger Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/std.jpg
- Video: frontend/public/reels/numpy/std.mp4
