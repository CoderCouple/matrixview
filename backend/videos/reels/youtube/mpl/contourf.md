# Matplotlib: contourf

## Title (pick one; first = recommended)

1. matplotlib contourf in 60 seconds: filled bands between levels #Shorts  (recommended)
2. How many bands does contourf(Z, levels=4) fill? #Shorts
3. contourf: n levels make n - 1 bands #Shorts

## Description

```
How matplotlib's ax.contourf works: it fills the band between each pair of neighbouring levels with one colour. levels=4 is a hint that becomes the round levels 0 to 10 in steps of 2, so a hill from 1 to 9 gets five bands. n levels always make n - 1 bands, and values outside the levels are left blank unless you pass extend.

Quiz: Z is a hill from 1 to 9. ax.contourf(Z, levels=4) fills how many bands?
A) 2  B) 3  C) 4  D) 5
(answer in the video)

Gotcha: n levels → n − 1 bands. ax.contourf(Z, [0, 3, 6, 9]) → 4 levels → 3 bands; ax.contourf(Z, [2, 5, 8]) → below 2, above 8: blank.

Try it yourself: https://matrixview-puce.vercel.app/matplotlib/grids-images/contourf?tab=animate

fig, ax = plt.subplots()
ax.contourf(Z, levels=4)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #Matplotlib #Python #DataVisualization #DataScience
```

## Tags

```
matplotlib contourf, ax.contourf, filled contour, contour plot python, matplotlib, data visualization, Matplotlib, Python, machine learning, MatrixView, visualization, Matplotlib tutorial
```

## Pinned comment

```
Quiz time: Z is a hill from 1 to 9. ax.contourf(Z, levels=4) fills how many bands? A) 2  B) 3  C) 4  D) 5 Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/mpl/contourf.jpg
- Video: frontend/public/reels/mpl/contourf.mp4
