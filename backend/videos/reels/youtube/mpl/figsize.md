# Matplotlib: figsize

## Title (pick one; first = recommended)

1. matplotlib figsize in 60 seconds: inches times dpi #Shorts  (recommended)
2. How many pixels is figsize=(5, 3)? matplotlib visualized #Shorts
3. figsize is in inches, not pixels #Shorts

## Description

```
How matplotlib's figsize works: the figure's size is given in inches, and its size in pixels is inches times dpi, so figsize=(5, 3) at dpi=100 is 500 by 300 pixels. The data decides the marks, the size only decides the pixels. Without figsize the default is 6.4 by 4.8 inches.

Quiz: plt.subplots(figsize=(5, 3), dpi=100). How many pixels is the figure?
A) 500 × 300  B) 5 × 3  C) 300 × 500  D) 640 × 480
(answer in the video)

Gotcha: figsize is in inches. figsize=(500, 300) → 500 inches wide!; figsize=(5, 3), dpi=100 → 500 × 300 pixels.

Try it yourself: https://matrixview-puce.vercel.app/matplotlib/figure-layout/figsize?tab=animate

fig, ax = plt.subplots(figsize=(5.0, 3.0), dpi=100)
ax.plot(y, marker='o')

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #Matplotlib #Python #DataVisualization #DataScience
```

## Tags

```
matplotlib figsize, figure size, dpi, plt.subplots, matplotlib, data visualization, Matplotlib, Python, machine learning, MatrixView, visualization, Matplotlib tutorial
```

## Pinned comment

```
Quiz time: plt.subplots(figsize=(5, 3), dpi=100). How many pixels is the figure? A) 500 × 300  B) 5 × 3  C) 300 × 500  D) 640 × 480 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/mpl/figsize.jpg
- Video: frontend/public/reels/mpl/figsize.mp4
