# Matplotlib: axvspan

## Title (pick one; first = recommended)

1. matplotlib axvspan in 60 seconds: shade a range of x #Shorts  (recommended)
2. How many points fall inside axvspan(2, 4)? #Shorts
3. axvspan(2, 4, 0.2) is not alpha: the matplotlib trap #Shorts

## Description

```
How matplotlib's ax.axvspan works: it shades a vertical band from xmin to xmax across the full height of the axes, to highlight a range of x. With axvspan(2, 4) the points at x = 2, 3 and 4 sit inside. The third positional argument is ymin as a fraction of the axes height, not alpha, so write alpha=0.2.

Quiz: y = [2, 5, 3, 6, 4, 7, 3, 5], ax.axvspan(2, 4). How many points sit inside the band?
A) 2  B) 8  C) 3  D) 4
(answer in the video)

Gotcha: 3rd argument is ymin, not alpha. ax.axvspan(2, 4, 0.2) → band starts 20% up; ax.axvspan(2, 4, alpha=0.2) → light, full height.

Try it yourself: https://matrixview-puce.vercel.app/matplotlib/axes-setup/axvspan?tab=animate

fig, ax = plt.subplots()
ax.plot(y, marker='o')
ax.axvspan(2.0, 4.0, color='C2', alpha=0.2)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #Matplotlib #Python #DataVisualization #DataScience
```

## Tags

```
matplotlib axvspan, ax.axvspan, shade region python, axhspan, matplotlib, data visualization, python plotting, Matplotlib, Python, machine learning, MatrixView, visualization, Matplotlib tutorial
```

## Pinned comment

```
Quiz time: y = [2, 5, 3, 6, 4, 7, 3, 5], ax.axvspan(2, 4). How many points sit inside the band? A) 2  B) 8  C) 3  D) 4 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/mpl/axvspan.jpg
- Video: frontend/public/reels/mpl/axvspan.mp4
