# Matplotlib: bar

## Title (pick one; first = recommended)

1. matplotlib ax.bar in 60 seconds: one value, one bar #Shorts  (recommended)
2. How many bars does ax.bar draw? matplotlib visualized #Shorts
3. Why ax.bar([3, 7, 2]) raises TypeError #Shorts

## Description

```
How matplotlib's ax.bar works: every value in height becomes one rectangle, centred on its x position and width data units wide (0.8 by default), measured up from 0. Five values give five bars. ax.bar needs both arguments: x positions first, then heights.

Quiz: ax.bar(range(5), [3, 7, 2, 5, 4]) draws how many rectangles?
A) 1  B) 5  C) 7  D) 21
(answer in the video)

Gotcha: x first, then height. ax.bar([3, 7, 2]) → TypeError: height missing; ax.bar(range(3), [3, 7, 2]) → x positions, then heights.

Try it yourself: https://matrixview-puce.vercel.app/matplotlib/basic-plots/bar?tab=animate

fig, ax = plt.subplots()
ax.bar(range(len(height)), height, width=0.8)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #Matplotlib #Python #DataVisualization #DataScience
```

## Tags

```
matplotlib bar chart, ax.bar, bar chart python, matplotlib, data visualization, plt.subplots, python plotting, Matplotlib, Python, machine learning, MatrixView, visualization, Matplotlib tutorial
```

## Pinned comment

```
Quiz time: ax.bar(range(5), [3, 7, 2, 5, 4]) draws how many rectangles? A) 1  B) 5  C) 7  D) 21 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/mpl/bar.jpg
- Video: frontend/public/reels/mpl/bar.mp4
