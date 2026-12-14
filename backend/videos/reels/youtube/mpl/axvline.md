# Matplotlib: axvline

## Title (pick one; first = recommended)

1. matplotlib axvline in 60 seconds: a line up at one x #Shorts  (recommended)
2. axvline ymax: fraction or data? matplotlib visualized #Shorts
3. axvline vs vlines explained #Shorts

## Description

```
How matplotlib's ax.axvline works: it draws a vertical line at one x value from the bottom edge of the axes to the top, whatever the y range. Its ymin and ymax are fractions of the axes height, so ymax=0.5 stops halfway up. For a line between two data y values, use ax.vlines(x, ymin, ymax).

Quiz: y = [2, 5, 3, 6, 4, 7, 3, 5], ax.axvline(3). Which point's value does the line pass through?
A) 6  B) 3  C) 4  D) 7
(answer in the video)

Gotcha: ymin, ymax are axes fractions. ax.axvline(3, ymax=0.5) → stops halfway up; ax.vlines(3, 2, 5) → y = 2 to 5, in data.

Try it yourself: https://matrixview-puce.vercel.app/matplotlib/axes-setup/axvline?tab=animate

fig, ax = plt.subplots()
ax.plot(y, marker='o')
ax.axvline(3.0, color='C3', linestyle='--')

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #Matplotlib #Python #DataVisualization #DataScience
```

## Tags

```
matplotlib axvline, ax.axvline, vertical line python, vlines, matplotlib, data visualization, python plotting, Matplotlib, Python, machine learning, MatrixView, visualization, Matplotlib tutorial
```

## Pinned comment

```
Quiz time: y = [2, 5, 3, 6, 4, 7, 3, 5], ax.axvline(3). Which point's value does the line pass through? A) 6  B) 3  C) 4  D) 7 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/mpl/axvline.jpg
- Video: frontend/public/reels/mpl/axvline.mp4
