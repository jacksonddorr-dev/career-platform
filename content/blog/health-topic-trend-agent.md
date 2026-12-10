---
title: Building an agent that spots trending health topics
date: 2026-12-10
summary: How I automated a daily check of which health topics are getting more attention than their peers, and how I kept the agent behind it honest.
---

Content teams that cover health need to know, every day, which topics are getting more attention than their peers. Working that out by hand is slow and easy to get wrong. So I automated it: a daily chart and summary that the team can check and trust, with help from an AI agent.

## Who it's for

Content strategists and editors who decide which health topics to update or publish next. They don't want a dashboard to dig through. They want a short answer they can act on.

## What I built

- **A daily data pull.** A scheduled job collects the previous day's Wikipedia pageviews for 10 health topics, such as Measles, Influenza and Diabetes. No one has to click anything.
- **Benchmarks computed in code.** Code compares each topic against its 28-day average and its all-time average. The model never does the math.
- **An agent with one tool.** The agent's only tool gets pageviews from the saved data. It uses the tool to work out what to look at, then builds charts, summaries and further visualizations from what it finds.

## The limits I set

- **It refuses topics that aren't in the data.** If someone asks about a topic it doesn't have, it says so instead of guessing.
- **It stops at 5 steps.** The step limit keeps tool use in check. On the last step the agent can't call the tool again, so it answers as well as it can with what it already has.

Here's what happens when someone asks about a topic that isn't in the data:

![The agent's web page with the question "How many views did Ebola get from 2026-10-01 to 2026-10-31?" It answers that it can't, because Ebola is not in the saved data, and lists the 10 topics it covers: Anxiety, Asthma, COVID-19, Depression, Diabetes, Hypertension, Influenza, Measles, Migraine and Semaglutide.](/static/blog/health-topic-agent-refusal.png)

## How I know it works

- **I check its answers against the data.** I compare what the agent says with numbers I compute straight from the CSV file.
- **I wrote eval tests** that check the agent's answers automatically.
- **I asked one known question at every stage.** As the app moved from staging to production, I asked the same question each time: *"Search the records for the keyword Measles from 2026-10-01 to 2026-10-31. Which day had the most views, and how many?"* The answer had to stay the same each time: October 6, with 4,378 views.

## What I learned

- **Easier than I expected:** setting up a scheduled run that checks the agent's and the staging site's status URLs.
- **Hardest:** finding the right step limit, and deciding which work the agent should do with tool calls and which belongs in plain code.
- **Worth the effort:** moving every change through staging before production felt tedious at times. But it showed me how a staging step catches errors before they reach production.
