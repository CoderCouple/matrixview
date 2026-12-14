# Matplotlib: scatter_c

## Title (pick one; first = recommended)

1. matplotlib scatter c= in 60 seconds: a third value as colour #Shorts  (recommended)
2. Which point turns yellow? matplotlib colormap visualized #Shorts
3. scatter c= vs color=: why color=[10, 20] fails #Shorts

## Description

```
How matplotlib colours scatter points by a third value: c is normalised from min to max and looked up in the colormap, so with viridis the smallest c is dark purple and the largest yellow. fig.colorbar adds the key as a second axes. Numbers go in c=, not color=, which raises a ValueError.

Quiz: ax.scatter(x, y, c=[10, 20, 30, 40, 50], cmap='viridis'). Which point is yellow?
A) c=10  B) c=30  C) c=40  D) c=50
(answer in the video)

Gotcha: c= for numbers, color= for colours. ax.scatter(x, y, color=c) → ValueError; ax.scatter(x, y, c=c) → values through the colormap.

Try it yourself: https://matrixview-puce.vercel.app/matplotlib/colour/scatter_c?tab=animate

fig, ax = plt.subplots()
sc = ax.scatter(x, y, c=c, cmap='viridis')
fig.colorbar(sc, ax=ax)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #Matplotlib #Python #DataVisualization #DataScience
```

## Tags

```
matplotlib scatter, scatter colormap, ax.scatter c, viridis, colorbar, matplotlib, data visualization, Matplotlib, Python, machine learning, MatrixView, visualization, Matplotlib tutorial
```

## Pinned comment

```
Quiz time: ax.scatter(x, y, c=[10, 20, 30, 40, 50], cmap='viridis'). Which point is yellow? A) c=10  B) c=30  C) c=40  D) c=50 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/mpl/scatter_c.jpg
- Video: frontend/public/reels/mpl/scatter_c.mp4
