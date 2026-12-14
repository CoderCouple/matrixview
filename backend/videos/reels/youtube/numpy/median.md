# NumPy: median

## Title (pick one; first = recommended)

1. np.median in 60 seconds: sort, then take the middle #Shorts  (recommended)
2. np.median([1, 2, 3, 4]) is 2.5, not 2! #Shorts
3. np.median vs torch.median: even counts explained #Shorts

## Description

```
How np.median works: each slice along the axis is sorted and the middle value is picked, so the axis disappears and a (2, 5) array with axis=1 gives (2,). With an even count NumPy averages the two middle values, while torch.median returns the lower one.

Quiz: What is np.median([1, 2, 3, 4])?
A) 2  B) 2.5  C) 3
(answer in the video)

Gotcha: Even count? NumPy averages. np.median([1, 2, 3, 4]) → 2.5: mean of the middle two; torch.median(t) → 2: the lower middle.

Try it yourself: https://matrixview-puce.vercel.app/numpy/reduction/median?tab=animate

np.median(x, axis=1)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #NumPy #Python #DataScience #MachineLearning
```

## Tags

```
np.median, numpy median, median, torch.median, reduction, axis, statistics, array shapes, NumPy, Python, machine learning, MatrixView, visualization, NumPy tutorial
```

## Pinned comment

```
Quiz time: What is np.median([1, 2, 3, 4])? A) 2  B) 2.5  C) 3 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/numpy/median.jpg
- Video: frontend/public/reels/numpy/median.mp4
