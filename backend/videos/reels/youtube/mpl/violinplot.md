# Matplotlib: violinplot

## Title (pick one; first = recommended)

1. matplotlib violinplot in 60 seconds: one violin per column #Shorts  (recommended)
2. Where does a violin end? matplotlib violinplot quiz #Shorts
3. matplotlib violinplot: medians are off by default #Shorts

## Description

```
How matplotlib's ax.violinplot works: every column of X becomes a mirrored, smoothed density (a KDE) that runs from the column's minimum to its maximum, with the tails cut off. A 4 by 2 array gives two violins at x = 1 and 2. Medians are off by default: pass showmedians=True.

Quiz: ax.violinplot(X), and column 0 is [2, 4, 6, 10]. Where does its body stop?
A) at 1.5 × IQR beyond the quartiles  B) at the min and max: 2 and 10  C) 3 standard deviations out  D) never: the KDE tails fade out
(answer in the video)

Gotcha: Medians are off by default. ax.violinplot(X) → no median line; ax.violinplot(X, showmedians=True) → median line drawn.

Try it yourself: https://matrixview-puce.vercel.app/matplotlib/distributions/violinplot?tab=animate

fig, ax = plt.subplots()
ax.violinplot(X, showmedians=True)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #Matplotlib #Python #DataVisualization #DataScience
```

## Tags

```
matplotlib violinplot, ax.violinplot, violin plot python, KDE, matplotlib, data visualization, Matplotlib, Python, machine learning, MatrixView, visualization, Matplotlib tutorial
```

## Pinned comment

```
Quiz time: ax.violinplot(X), and column 0 is [2, 4, 6, 10]. Where does its body stop? A) at 1.5 × IQR beyond the quartiles  B) at the min and max: 2 and 10  C) 3 standard deviations out  D) never: the KDE tails fade out Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/mpl/violinplot.jpg
- Video: frontend/public/reels/mpl/violinplot.mp4
