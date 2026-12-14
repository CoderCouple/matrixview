# pandas: map

## Title (pick one; first = recommended)

1. pandas map in 60 seconds: why you get NaN #Shorts  (recommended)
2. pandas map vs replace, visualized #Shorts
3. pandas Series.map with a dict: missing keys become NaN #Shorts

## Description

```
How Series.map works with a dictionary: each value is looked up and replaced by its match, keeping the same index and length. A value with no key becomes NaN, so Lima turns into NaN here. Use replace to leave unmatched values unchanged.

Quiz: s is Paris, Tokyo, Paris, Lima. With s.map(dict(Paris='France', Tokyo='Japan')), what does Lima become?
A) 'Lima'  B) 'Peru'  C) NaN  D) KeyError
(answer in the video)

Gotcha: Missing keys become NaN. s.map(d) → Lima → NaN; s.replace(d) → Lima stays Lima.

Try it yourself: https://matrixview-puce.vercel.app/pandas/transform/map?tab=animate

s.map(dict(Paris='France', Tokyo='Japan'))

⭐ MatrixView is open source: star or fork it on GitHub → https://github.com/CoderCouple/matrixview

#Shorts #pandas #Python #DataScience #DataAnalysis
```

## Tags

```
pandas map, Series.map, dictionary mapping, pandas replace, NaN, recode values, pandas tutorial, data cleaning, pandas, DataFrame, Python, machine learning, MatrixView, visualization
```

## Pinned comment

```
Quiz time: s is Paris, Tokyo, Paris, Lima. With s.map(dict(Paris='France', Tokyo='Japan')), what does Lima become? A) 'Lima'  B) 'Peru'  C) NaN  D) KeyError Comment your answer before you watch to the end! Open source, star it: https://github.com/CoderCouple/matrixview
```

## Settings

- Category: Education
- Made for kids: No
- Language: English
- Altered or synthetic content: Yes (AI voiceover, ElevenLabs)
- Thumbnail: frontend/public/reels/pandas/map.jpg
- Video: frontend/public/reels/pandas/map.mp4
