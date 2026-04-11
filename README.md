🎬 AI Entertainment Newsletter Generator
This project defines a fully automated, multi-agent workflow designed to generate high-quality, verified, and professionally formatted entertainment newsletters. The pipeline handles everything from web scraping and fact-checking to writing, reviewing, and publishing.

🔄 Workflow Overview
The pipeline consists of five sequential tasks, each handled by a specialized AI agent. The output of each task serves as the context for the next step in the sequence.

Search ➡️ 2. Analyze ➡️ 3. Write ➡️ 4. Review ➡️ 5. Publish

🤖 Agents & Tasks
1. 🕵️‍♂️ Searcher (search_task)
Role: Data Gatherer

Description: Searches the web for the latest entertainment news based on a provided {topic}.

Inputs: topic (string, 3-100 characters).

Configuration: 60-second timeout, maximum of 2 retries.

Expected Output: A raw, numbered list of at least 7 (target 10+) news items, including the headline, source name, URL, ISO date, and a 2-3 sentence summary.

2. 🧠 Analyst (analysis_task)
Role: Fact-checker and Data Cleaner

Description: Processes the raw data provided by the Searcher. It filters out off-topic items and articles older than 30 days. It also removes duplicate headlines, validates source URLs, and ensures dates follow the ISO 8601 standard.

Expected Output: A cleaned list of a minimum of 3 verified news items, preserving citations for the writing phase.

3. ✍️ Writer (writing_task)
Role: Content Creator

Description: Uses the verified facts from the Analyst to draft a Markdown newsletter. The writer is strictly instructed not to invent facts and must adhere to a specific structural template.

Expected Output: A fully drafted Markdown newsletter containing 5 required sections (Top Story, Casting Buzz, Box Office Tracker, One to Watch, and Sources).

4. 🧐 Reviewer (review_task)
Role: Quality Assurance Editor

Description: Inspects the Writer's draft to ensure 100% compliance with guidelines. It verifies that all 5 sections are present, checks for Markdown syntax errors, ensures a friendly/professional tone, and explicitly removes any claims not supported by the Analyst's verified data.

Expected Output: The final, clean, publication-ready Markdown newsletter (outputting only the newsletter with no meta-commentary).

5. 🚀 Publisher (publish_task)
Role: Distributor

Description: Prepares the reviewed draft for final distribution. It adds publication metadata, performs a final live check on source URLs (expecting 200 HTTP status codes), generates an alternative plain-text version, and saves the file to a designated directory.

Expected Output: A publication confirmation log detailing the file path, timestamp, and distribution status.

📝 Newsletter Template
The Writer agent generates the final newsletter strictly using the following Markdown template:

Markdown
---
# 🎬 {topic} — {today_date}

## 📰 Top Story
[Most important item — 2 paragraphs]

## 🎭 Casting Buzz
* [Casting/actor news — with source links]

## 💰 Box Office Tracker
* [Box office items — with numbers if available]

## 👀 One to Watch
[Upcoming film worth tracking — 1 paragraph]

## 🔗 Sources
1. https://open.spotify.com/track/0Jlcvv8IykzHaSmj49uNW8
2. https://open.spotify.com/track/3jVtllWS5CFFWLQng8sKsr
---
⚙️ Pipeline Configuration
Global Variables
topic: The specific entertainment subject (e.g., "Marvel Cinematic Universe", "Oscars 2024").

today_date: Automatically populated with the current date (YYYY-MM-DD).

Quality Gates & Thresholds
Max Article Age: 30 days

Minimum Sources Required: 3 (after cleaning)

Unsupported Claims Allowed: 0

Markdown Errors Allowed: 0

Output Directory: /newsletters/{YYYY-MM-DD}_{topic_slug}.md
