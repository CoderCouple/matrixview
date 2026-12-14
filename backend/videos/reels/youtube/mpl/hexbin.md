# Matplotlib: hexbin

## Title (pick one; first = recommended)

1. matplotlib hexbin in 60 seconds: points become hexagon counts #Shorts  (recommended)
2. How many hexagons does hexbin draw? matplotlib visualized #Shorts
3. Why ax.hexbin draws 11,558 hexagons by default #Shorts

## Description

```
How matplotlib's ax.hexbin works: the plane is tiled with hexagons and each one is coloured by how many points are nearest its centre. The number of hexagons comes from gridsize, not from the data: gridsize=2 gives 8 hexagons. The default gridsize of 100 draws 11,558 hexagons, so start small.

Quiz: x and y hold 8 points. ax.hexbin(x, y, gridsize=2) draws how many hexagons?
A) 2  B) 4  C) 6  D) 8
(answer in the video)

Gotcha: Default gridsize is 100. ax.hexbin(x, y) → gridsize=100: 11,558 hexagons; ax.hexbin(x, y, gridsize=2) → 8 hexagons.

Try it yourself: https://matrixview-puce.vercel.app/matplotlib/distributions/hexbin?tab=animate

fig, ax = plt.subplots()
ax.hexbin(x, y, gridsize=2)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #Matplotlib #Python #DataVisualization #DataScience
```

## Tags

```
matplotlib hexbin, ax.hexbin, 2d histogram python, gridsize, density plot, matplotlib, data visualization, Matplotlib, Python, machine learning, MatrixView, visualization, Matplotlib tutorial
```

## Pinned comment

```
Quiz time: x and y hold 8 points. ax.hexbin(x, y, gridsize=2) draws how many hexagons? A) 2  B) 4  C) 6  D) 8 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/mpl/hexbin.jpg
- Video: frontend/public/reels/mpl/hexbin.mp4
