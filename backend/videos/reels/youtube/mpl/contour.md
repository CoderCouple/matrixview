# Matplotlib: contour

## Title (pick one; first = recommended)

1. matplotlib contour in 60 seconds: lines of equal height #Shorts  (recommended)
2. How many lines does contour(Z, levels=4) draw? #Shorts
3. Why contour levels=4 is only a hint #Shorts

## Description

```
How matplotlib's ax.contour works: it draws lines of equal height through a 2-D grid, one per level the surface crosses. levels=4 is only a hint: matplotlib picks round levels 0, 2, 4, 6, 8, 10, and on a hill from 1 to 9 only four of them draw a line. Pass an increasing list for exact levels.

Quiz: Z is a hill from 1 to 9. ax.contour(Z, levels=4) draws how many contour lines?
A) 3  B) 4  C) 5  D) 6
(answer in the video)

Gotcha: Level lists must increase. ax.contour(Z, levels=[6, 3]) → ValueError: not increasing; ax.contour(Z, levels=[3, 6]) → exactly two lines.

Try it yourself: https://matrixview-puce.vercel.app/matplotlib/grids-images/contour?tab=animate

fig, ax = plt.subplots()
ax.contour(Z, levels=4)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #Matplotlib #Python #DataVisualization #DataScience
```

## Tags

```
matplotlib contour, ax.contour, contour plot python, levels, matplotlib, data visualization, Matplotlib, Python, machine learning, MatrixView, visualization, Matplotlib tutorial
```

## Pinned comment

```
Quiz time: Z is a hill from 1 to 9. ax.contour(Z, levels=4) draws how many contour lines? A) 3  B) 4  C) 5  D) 6 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/mpl/contour.jpg
- Video: frontend/public/reels/mpl/contour.mp4
