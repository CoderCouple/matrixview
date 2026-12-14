# Matplotlib: ecdf

## Title (pick one; first = recommended)

1. matplotlib ecdf in 60 seconds: one step per value #Shorts  (recommended)
2. How high is the ECDF at x = 2? matplotlib visualized #Shorts
3. Why ax.ecdf raises ValueError on NaN #Shorts

## Description

```
How matplotlib's ax.ecdf works: it sorts the values and draws a staircase that climbs 1/n at each one, so its height at t is the fraction of values at most t. Four values give steps of a quarter, from 0 to 1. ax.ecdf raises a ValueError on NaN, so drop them first.

Quiz: ax.ecdf([3, 1, 4, 2]). How high is the staircase at x = 2?
A) 2  B) 0.25  C) 0.5  D) 0.75
(answer in the video)

Gotcha: No NaNs allowed. ax.ecdf([1, np.nan, 3]) → ValueError: no NaNs; ax.ecdf(x[~np.isnan(x)]) → drop NaNs first.

Try it yourself: https://matrixview-puce.vercel.app/matplotlib/distributions/ecdf?tab=animate

fig, ax = plt.subplots()
ax.ecdf(x)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #Matplotlib #Python #DataVisualization #DataScience
```

## Tags

```
matplotlib ecdf, ax.ecdf, empirical cdf, cumulative distribution, matplotlib, data visualization, statistics python, Matplotlib, Python, machine learning, MatrixView, visualization, Matplotlib tutorial
```

## Pinned comment

```
Quiz time: ax.ecdf([3, 1, 4, 2]). How high is the staircase at x = 2? A) 2  B) 0.25  C) 0.5  D) 0.75 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/mpl/ecdf.jpg
- Video: frontend/public/reels/mpl/ecdf.mp4
