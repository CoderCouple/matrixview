# Matplotlib: pie

## Title (pick one; first = recommended)

1. matplotlib ax.pie in 60 seconds: one value, one wedge #Shorts  (recommended)
2. Where does a matplotlib pie chart start? #Shorts
3. matplotlib pie: why 0.2 and 0.3 fill the whole circle #Shorts

## Description

```
How matplotlib's ax.pie works: every value becomes one wedge sized by its share of the total, starting at 3 o'clock and going counter-clockwise. Five, three and two give wedges of 50, 30 and 20 percent. Values are always normalised to fill the circle unless you pass normalize=False.

Quiz: ax.pie([5, 3, 2]). Where does wedge A start, and which way do wedges go?
A) 12 o'clock, clockwise  B) 12 o'clock, counter-clockwise  C) 3 o'clock, clockwise  D) 3 o'clock, counter-clockwise
(answer in the video)

Gotcha: Values always fill the circle. ax.pie([.2, .3]) → full circle: 40% / 60%; ax.pie([.2, .3], normalize=False) → half a circle.

Try it yourself: https://matrixview-puce.vercel.app/matplotlib/basic-plots/pie?tab=animate

fig, ax = plt.subplots()
labels = list('ABCDEFGHIJKLMNOPQRSTUVWXYZ')[:len(x)]
ax.pie(x, labels=labels, autopct='%1.0f%%' if True else None)

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #Matplotlib #Python #DataVisualization #DataScience
```

## Tags

```
matplotlib pie chart, ax.pie, pie chart python, autopct, matplotlib, data visualization, Matplotlib, Python, machine learning, MatrixView, visualization, Matplotlib tutorial
```

## Pinned comment

```
Quiz time: ax.pie([5, 3, 2]). Where does wedge A start, and which way do wedges go? A) 12 o'clock, clockwise  B) 12 o'clock, counter-clockwise  C) 3 o'clock, clockwise  D) 3 o'clock, counter-clockwise Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/mpl/pie.jpg
- Video: frontend/public/reels/mpl/pie.mp4
