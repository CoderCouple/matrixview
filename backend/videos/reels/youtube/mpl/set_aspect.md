# Matplotlib: set_aspect

## Title (pick one; first = recommended)

1. matplotlib set_aspect('equal') in 60 seconds #Shorts  (recommended)
2. Why your circle looks like an ellipse in matplotlib #Shorts
3. set_aspect('equal'): what actually changes? #Shorts

## Description

```
How matplotlib's ax.set_aspect works: 'equal' makes one data unit as long on x as on y, so a circle looks round instead of squashed. By default it keeps the limits and shrinks the axes box; the figure size doesn't change. Only 'equal', 'auto' or a positive number are accepted.

Quiz: Twelve points on a circle, then ax.set_aspect('equal'). What does matplotlib change?
A) The data values  B) The axes box size  C) The figure size  D) The x limits
(answer in the video)

Gotcha: 'equal', 'auto' or a number. ax.set_aspect('square') → ValueError; ax.set_aspect('equal') → 1 x unit = 1 y unit.

Try it yourself: https://matrixview-puce.vercel.app/matplotlib/axes-setup/set_aspect?tab=animate

fig, ax = plt.subplots()
ax.scatter(x, y)
ax.set_aspect('equal')

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #Matplotlib #Python #DataVisualization #DataScience
```

## Tags

```
matplotlib set_aspect, ax.set_aspect, equal aspect ratio, matplotlib, scatter plot, data visualization, python plotting, Matplotlib, Python, machine learning, MatrixView, visualization, Matplotlib tutorial
```

## Pinned comment

```
Quiz time: Twelve points on a circle, then ax.set_aspect('equal'). What does matplotlib change? A) The data values  B) The axes box size  C) The figure size  D) The x limits Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/mpl/set_aspect.jpg
- Video: frontend/public/reels/mpl/set_aspect.mp4
