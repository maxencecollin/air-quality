# Module 8 — Data Visualization

Charts:
- Big Idea #1 (given): [module_8_BG1.png](module_8_BG1.png)
- Big Idea #2 (capacity gap): [module_8_BG2.png](module_8_BG2.png)
- Big Idea #3 (air_quality, Kampala): [module_8_BG3.png](module_8_BG3.png)

![Big Idea #3](module_8_BG3.png)

The questions below are about the third chart, made on the `air_quality` data.

## 1. Who am I in this scenario?

I speak for the environment and public health office of Kampala Capital City Authority (KCCA), the city administration. My job is to protect people's health from air pollution, but I need a budget from the council to act.

## 2. Who is my audience, and what do I ask them?

My audience is Kampala's city council, the people who vote the city budget. They are not data scientists and they have little time.

I ask them to fund a PM2.5 alert system for December to February: public warnings when the air is bad, and advice for schools, hospitals and people at risk (children, old people, people with asthma).

## 3. My Big Idea

Let's fund a pollution alert system for December to February, because in both years we measured, Kampala's air was at its worst in these months, at two to three times the WHO limit.

## 4. Justification of Steps 2 to 4

**Step 2 — chart type.** The message is about *when* the air is bad, so time must be on the x-axis. I chose one line of the monthly mean PM2.5, from January 2023 to February 2024. Kampala is the only city with data over a full year, so it is the only one where a seasonal pattern is visible.

- I did not use a bar per month: with 14 months, a line shows the rise and fall of the season more clearly.
- I did not compare the four cities: the other cities have only a few months of data, so comparing them over time would be misleading, and it is not the council's question.
- I used monthly means and not daily values. Daily values go up and down a lot and hide the seasonal pattern.
- The y-axis starts at 0, so the size of the peaks is not exaggerated.

**Step 3 — what I removed.**

- The top and right borders: they carry no information.
- The legend: there is only one line, and its name is in the title, in the same color.
- The raw dates like `2023-01`: the months are written in three letters (`JAN`, `FEB`…), and the year appears only under January, instead of on every tick.
- I kept a tick for every month, because the message is about specific months.
- The title is left-aligned, so it is the first thing read.

**Step 4 — what I focused on.**

- The December–February months, in both years. The line is vivid only there and faded elsewhere, and these months are labeled with their value (27 and 30 in 2023, then 30, 41 and 35 in 2024), so the council does not have to read the y-axis.
- The area between the line and the WHO limit is filled only in these months. It shows how far above the limit the air is, exactly when I ask for action.
- The WHO 24-hour guideline (15 µg/m³) is a grey dashed line with a direct label. It gives a reference point without stealing attention.
- One color only: purple (`#785EF0`) from the IBM palette, which stays readable for colorblind people. I did not reuse blue, orange or pink, because they already mean something in the first two charts.
- The title gives the action first ("Fund alerts for December–February"), then the reason, with "Kampala's PM2.5" colored like the line.

With the "close your eyes" test, the first thing I see is the high point of January 2024 and the two shaded periods, which is the message.

## Limits

- We only have two December–February periods (and only January–February for the first one). "Both years" is true, but two years is not enough to prove it happens every year. The council could ask for more years of data.
- The WHO limit of 15 µg/m³ is for a 24-hour mean, and I compare it with monthly means. A monthly mean above 15 means that many days were above the limit, but it is not exactly the same measure.
- June to August is also high (22–24 µg/m³), and it is also a dry season in Uganda. I did not highlight it, because the December–February peak is clearly higher. A second alert period could be discussed later.
