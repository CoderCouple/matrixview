# Matplotlib: boxplot

## Title (pick one; first = recommended)

1. matplotlib boxplot in 60 seconds: one box per column #Shorts  (recommended)
2. How many boxes does ax.boxplot draw? matplotlib quiz #Shorts
3. matplotlib 3.11: boxplot labels= is now tick_labels= #Shorts

## Description

```
How matplotlib's ax.boxplot works: every column of X becomes one box from Q1 to Q3 with a median line, whiskers to the furthest points within 1.5 IQR, and outliers as fliers. A 6 by 2 array gives two boxes at x = 1 and 2. In matplotlib 3.11 the labels argument is gone: use tick_labels.

Quiz: X.shape == (6, 2), ax.boxplot(X). How many boxes?
A) 1  B) 6  C) 2  D) 12
(answer in the video)

Gotcha: labels= is now tick_labels=. ax.boxplot(X, labels=names) → TypeError in 3.11; ax.boxplot(X, tick_labels=names) → a name under each box.

Try it yourself: https://matrixview-puce.vercel.app/matplotlib/distributions/boxplot?tab=animate

fig, ax = plt.subplots()
ax.boxplot(X)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #Matplotlib #Python #DataVisualization #DataScience
```

## Tags

```
matplotlib boxplot, ax.boxplot, box plot python, outliers, tick_labels, matplotlib, data visualization, Matplotlib, Python, machine learning, MatrixView, visualization, Matplotlib tutorial
```

## Pinned comment

```
Quiz time: X.shape == (6, 2), ax.boxplot(X). How many boxes? A) 1  B) 6  C) 2  D) 12 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/mpl/boxplot.jpg
- Video: frontend/public/reels/mpl/boxplot.mp4
