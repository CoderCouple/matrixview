# Matplotlib: subplot_mosaic

## Title (pick one; first = recommended)

1. matplotlib subplot_mosaic in 60 seconds: layouts from text #Shorts  (recommended)
2. How many axes does subplot_mosaic('AB;AC') make? #Shorts
3. subplot_mosaic returns a dict, not an array #Shorts

## Description

```
How matplotlib's plt.subplot_mosaic works: a little text picture sets the layout, one panel per distinct letter and one row per semicolon. 'AB;AC' makes three axes on a 2 by 2 grid, with A spanning the left column. The result is a dict keyed by letter, so write axd['B'], not axd[0, 1].

Quiz: fig, axd = plt.subplot_mosaic('AB;AC') creates how many axes?
A) 2  B) 3  C) 4  D) 6
(answer in the video)

Gotcha: axd is a dict. axd[0, 1] → KeyError: it's a dict; axd['B'] → panel B.

Try it yourself: https://matrixview-puce.vercel.app/matplotlib/figure-layout/subplot_mosaic?tab=animate

fig, axd = plt.subplot_mosaic('AB;AC')
for name, row in zip('ABC', Y):
    axd[name].plot(row, marker='o')

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #Matplotlib #Python #DataVisualization #DataScience
```

## Tags

```
matplotlib subplot_mosaic, plt.subplot_mosaic, subplot layout, multiple plots python, matplotlib, data visualization, Matplotlib, Python, machine learning, MatrixView, visualization, Matplotlib tutorial
```

## Pinned comment

```
Quiz time: fig, axd = plt.subplot_mosaic('AB;AC') creates how many axes? A) 2  B) 3  C) 4  D) 6 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/mpl/subplot_mosaic.jpg
- Video: frontend/public/reels/mpl/subplot_mosaic.mp4
