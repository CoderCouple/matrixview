# Matplotlib: subplots

## Title (pick one; first = recommended)

1. matplotlib plt.subplots in 60 seconds: a grid of axes #Shorts  (recommended)
2. Which subplot gets Y[2]? plt.subplots visualized #Shorts
3. Why axes[0, 2] raises IndexError with plt.subplots(1, 3) #Shorts

## Description

```
How matplotlib's plt.subplots works: one call makes an nrows by ncols grid of axes, and axes.flat walks it row by row, so in a 2 by 2 grid the third panel is axes[1, 0]. A single row or column is squeezed to a 1-D array: plt.subplots(1, 3) gives shape (3,), so index it with axes[2].

Quiz: fig, axes = plt.subplots(2, 2), then for ax, row in zip(axes.flat, Y). Which axes plots Y[2]?
A) axes[0, 2]  B) axes[0, 1]  C) axes[1, 0]  D) axes[1, 1]
(answer in the video)

Gotcha: One row → 1-D axes. fig, axes = plt.subplots(1, 3) → axes.shape is (3,); axes[0, 2] → IndexError: use axes[2].

Try it yourself: https://matrixview-puce.vercel.app/matplotlib/figure-layout/subplots?tab=animate

fig, axes = plt.subplots(2, 2, sharey=True)
for ax, row in zip(axes.flat, Y):
    ax.plot(row, marker='o')

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #Matplotlib #Python #DataVisualization #DataScience
```

## Tags

```
matplotlib subplots, plt.subplots, subplot grid, multiple plots python, matplotlib, data visualization, Matplotlib, Python, machine learning, MatrixView, visualization, Matplotlib tutorial
```

## Pinned comment

```
Quiz time: fig, axes = plt.subplots(2, 2), then for ax, row in zip(axes.flat, Y). Which axes plots Y[2]? A) axes[0, 2]  B) axes[0, 1]  C) axes[1, 0]  D) axes[1, 1] Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/mpl/subplots.jpg
- Video: frontend/public/reels/mpl/subplots.mp4
