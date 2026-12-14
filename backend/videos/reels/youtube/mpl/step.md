# Matplotlib: step

## Title (pick one; first = recommended)

1. matplotlib ax.step in 60 seconds: flat steps, then jumps #Shorts  (recommended)
2. where='pre' vs 'post' in matplotlib step #Shorts
3. How high is the step? matplotlib ax.step visualized #Shorts

## Description

```
How matplotlib's ax.step works: like plot, every (x[i], y[i]) pair is a vertex, but neighbours are joined by flat steps. The default where='pre' holds y[i] on the stretch before x[i]; pass where='post' to hold each value until the next point.

Quiz: ax.step([0, 1, 2, 3, 4], [1, 3, 2, 4, 2], where='pre'). The line's height between x = 0 and x = 1?
A) 1  B) 3  C) 2  D) 4
(answer in the video)

Gotcha: The default is pre, not post. ax.step(x, y) → pre: y[i] held before x[i]; ax.step(x, y, where='post') → post: y[i] held after x[i].

Try it yourself: https://matrixview-puce.vercel.app/matplotlib/basic-plots/step?tab=animate

fig, ax = plt.subplots()
ax.step(x, y, where='pre')

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #Matplotlib #Python #DataVisualization #DataScience
```

## Tags

```
matplotlib step plot, ax.step, step function python, drawstyle, matplotlib, data visualization, Matplotlib, Python, machine learning, MatrixView, visualization, Matplotlib tutorial
```

## Pinned comment

```
Quiz time: ax.step([0, 1, 2, 3, 4], [1, 3, 2, 4, 2], where='pre'). The line's height between x = 0 and x = 1? A) 1  B) 3  C) 2  D) 4 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/mpl/step.jpg
- Video: frontend/public/reels/mpl/step.mp4
