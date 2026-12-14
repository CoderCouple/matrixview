# Matplotlib: barh

## Title (pick one; first = recommended)

1. matplotlib ax.barh in 60 seconds: horizontal bars #Shorts  (recommended)
2. Which bar is on top in ax.barh? matplotlib visualized #Shorts
3. barh width vs height: matplotlib's swapped names #Shorts

## Description

```
How matplotlib's ax.barh works: every value becomes one horizontal bar, measured from 0 along x, with bar 0 at the bottom. So the last value ends up on top; call ax.invert_yaxis() to flip it. In barh, width is the bar's length and height is its thickness, the opposite of ax.bar.

Quiz: ax.barh(range(5), [3, 7, 2, 5, 4]). Which value's bar is drawn on top?
A) 3, the first  B) 7, the largest  C) 4, the last  D) 2, the smallest
(answer in the video)

Gotcha: width = length, height = thickness. ax.barh(y, width) → width: bar length; ax.barh(y, w, height=0.8) → height: bar thickness.

Try it yourself: https://matrixview-puce.vercel.app/matplotlib/basic-plots/barh?tab=animate

fig, ax = plt.subplots()
ax.barh(range(len(width)), width, height=0.8)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #Matplotlib #Python #DataVisualization #DataScience
```

## Tags

```
matplotlib barh, ax.barh, horizontal bar chart python, matplotlib, data visualization, python plotting, Matplotlib, Python, machine learning, MatrixView, visualization, Matplotlib tutorial
```

## Pinned comment

```
Quiz time: ax.barh(range(5), [3, 7, 2, 5, 4]). Which value's bar is drawn on top? A) 3, the first  B) 7, the largest  C) 4, the last  D) 2, the smallest Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/mpl/barh.jpg
- Video: frontend/public/reels/mpl/barh.mp4
