# Matplotlib: set_ylim

## Title (pick one; first = recommended)

1. matplotlib set_ylim in 60 seconds: values outside are clipped #Shorts  (recommended)
2. What happens to a point above ax.set_ylim? matplotlib visualized #Shorts
3. Why plotting after set_ylim doesn't widen the axis #Shorts

## Description

```
How matplotlib's ax.set_ylim works: it replaces autoscaling with a fixed y window, and points outside it are clipped, not moved. Eight values with set_ylim(-1, 1) still give eight points; the 1.8 and the -1.4 run off the edges. Once limits are set, autoscaling is off, so data plotted later won't widen the range.

Quiz: y = [0.5, -0.3, 1.8, …], ax.set_ylim(-1, 1). What happens to the 1.8?
A) It's moved down to 1  B) It's clipped off the top  C) It's deleted from the line  D) The top limit grows to 1.8
(answer in the video)

Gotcha: Fixed limits stay fixed. ax.set_ylim(-1, 1) → autoscale is now off; ax.plot([5, 5]) → hidden: y still tops out at 1.

Try it yourself: https://matrixview-puce.vercel.app/matplotlib/axes-setup/set_ylim?tab=animate

fig, ax = plt.subplots()
ax.plot(y, marker='o')
ax.set_ylim(-1.0, 1.0)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #Matplotlib #Python #DataVisualization #DataScience
```

## Tags

```
matplotlib set_ylim, ax.set_ylim, axis limits python, matplotlib, autoscale, data visualization, python plotting, Matplotlib, Python, machine learning, MatrixView, visualization, Matplotlib tutorial
```

## Pinned comment

```
Quiz time: y = [0.5, -0.3, 1.8, …], ax.set_ylim(-1, 1). What happens to the 1.8? A) It's moved down to 1  B) It's clipped off the top  C) It's deleted from the line  D) The top limit grows to 1.8 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/mpl/set_ylim.jpg
- Video: frontend/public/reels/mpl/set_ylim.mp4
