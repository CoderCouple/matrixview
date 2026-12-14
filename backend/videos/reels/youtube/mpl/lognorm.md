# Matplotlib: lognorm

## Title (pick one; first = recommended)

1. matplotlib LogNorm in 60 seconds: colours on a log scale #Shorts  (recommended)
2. Where does 10 land on a log colormap? matplotlib visualized #Shorts
3. Why LogNorm(vmin=0) raises ValueError #Shorts

## Description

```
How matplotlib's LogNorm colours an image: each power of ten gets an equal share of the colormap, so for values from 1 to 1000, ten sits a third of the way up and a hundred two thirds. A linear scale would put ten at about 1 percent. Log scales need positive values: LogNorm(vmin=0) raises a ValueError.

Quiz: Z spans 1 … 1000, ax.imshow(Z, norm=LogNorm()). Where does 10 sit on the colormap?
A) about 1%  B) 10%  C) a third  D) halfway
(answer in the video)

Gotcha: Log scale: positive values only. LogNorm(vmin=0, vmax=1000) → ValueError; LogNorm(vmin=1, vmax=1000) → starts at 1.

Try it yourself: https://matrixview-puce.vercel.app/matplotlib/colour/lognorm?tab=animate

from matplotlib.colors import LogNorm
fig, ax = plt.subplots()
norm = LogNorm() if 'log' == "log" else None
im = ax.imshow(Z, norm=norm)
fig.colorbar(im, ax=ax)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #Matplotlib #Python #DataVisualization #DataScience
```

## Tags

```
matplotlib LogNorm, log color scale, imshow, colorbar, colormap, matplotlib, data visualization, Matplotlib, Python, machine learning, MatrixView, visualization, Matplotlib tutorial
```

## Pinned comment

```
Quiz time: Z spans 1 … 1000, ax.imshow(Z, norm=LogNorm()). Where does 10 sit on the colormap? A) about 1%  B) 10%  C) a third  D) halfway Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/mpl/lognorm.jpg
- Video: frontend/public/reels/mpl/lognorm.mp4
