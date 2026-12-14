# Matplotlib: axhline

## Title (pick one; first = recommended)

1. matplotlib axhline in 60 seconds: a line across at one y #Shorts  (recommended)
2. axhline vs hlines: fractions or data? matplotlib visualized #Shorts
3. How many points are above the line? matplotlib axhline #Shorts

## Description

```
How matplotlib's ax.axhline works: it draws a horizontal line at one y value from the left edge of the axes to the right, whatever the x range. Its xmin and xmax are fractions of the axes width, not data values. For a line between two data x values, use ax.hlines(y, xmin, xmax).

Quiz: y = [2, 5, 3, 6, 4, 7, 3, 5], ax.axhline(4). How many points are above the line?
A) 3  B) 5  C) 8  D) 4
(answer in the video)

Gotcha: xmin, xmax are axes fractions. ax.axhline(4, 0.25, 0.75) → middle half of the width; ax.hlines(4, 2, 5) → x = 2 to 5, in data.

Try it yourself: https://matrixview-puce.vercel.app/matplotlib/axes-setup/axhline?tab=animate

fig, ax = plt.subplots()
ax.plot(y, marker='o')
ax.axhline(4.0, color='C3', linestyle='--')

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #Matplotlib #Python #DataVisualization #DataScience
```

## Tags

```
matplotlib axhline, ax.axhline, horizontal line python, hlines, matplotlib, threshold line, data visualization, Matplotlib, Python, machine learning, MatrixView, visualization, Matplotlib tutorial
```

## Pinned comment

```
Quiz time: y = [2, 5, 3, 6, 4, 7, 3, 5], ax.axhline(4). How many points are above the line? A) 3  B) 5  C) 8  D) 4 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/mpl/axhline.jpg
- Video: frontend/public/reels/mpl/axhline.mp4
