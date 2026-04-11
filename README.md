🎬 AI Entertainment Newsletter Generator
This project defines a fully automated, multi-agent workflow designed to generate high-quality, verified, and professionally formatted entertainment newsletters. The pipeline handles everything from web scraping and fact-checking to writing, reviewing, and publishing.

🔄 Workflow Overview
The pipeline consists of five sequential tasks, each handled by a specialized AI agent. The output of each task serves as the context for the next step in the sequence.

Search ➡️ Analyze (with strict filtering) ➡️ Write ➡️ Review ➡️ Publish

🤖 Agents & Tasks
1. 🕵️‍♂️ Searcher (search_task)
Role: Data Gatherer

Description: Searches the web for the latest entertainment news based on a provided {topic}.

Configuration: 60-second timeout, maximum of 2 retries.

Expected Output: A raw, numbered list of at least 7 (target 10+) news items, including the headline, source name, URL, ISO date, and a 2-3 sentence summary.

2. 🧠 Analyst (analysis_task)
Role: Fact-checker and Data Cleaner

Description: Processes the raw data provided by the Searcher. It filters out off-topic items and articles older than 30 days. It strictly rejects audio/streaming platforms (Spotify, Apple), social media, and forums, favoring trusted entertainment journalism (Variety, Deadline, etc.).

Expected Output: A cleaned list of a minimum of 3 verified news items, preserving citations for the writing phase.

3. ✍️ Writer (writing_task)
Role: Content Creator

Description: Uses the verified facts from the Analyst to draft a Markdown newsletter. The writer is strictly instructed not to invent facts and must adhere to a specific structural template.

Expected Output: A fully drafted Markdown newsletter containing 5 required sections (Top Story, Casting Buzz, Box Office Tracker, One to Watch, and Sources).

4. 🧐 Reviewer (review_task)
Role: Quality Assurance Editor

Description: Inspects the Writer's draft to ensure 100% compliance with guidelines. It verifies all 5 sections are present, checks for Markdown syntax errors, and explicitly removes any claims not supported by the Analyst's verified data.

Expected Output: The final, clean, publication-ready Markdown newsletter.

5. 🚀 Publisher (publish_task)
Role: Distributor

Description: Prepares the reviewed draft for final distribution. It adds publication metadata, performs a live check on source URLs (expecting 200 HTTP status codes), generates a plain-text version, and saves the file.

Expected Output: A publication confirmation log detailing the file path, timestamp, and distribution status.

⚙️ Full Configuration YAML
YAML
search_task:
  description: >
    Search the web for the latest news about: {topic}
    Return minimum 7 news items (target 10+). For each include:
    - Headline, Source name, Source URL, Date (ISO format), 2-3 sentence summary
  expected_output: A numbered list of 7+ raw news items with headline, source, URL, date, and summary.
  agent: searcher
  inputs:
    topic:
      type: string
      min_length: 3
      max_length: 100
      description: "Entertainment news topic to search for"
  config:
    timeout_seconds: 60
    max_retries: 2
    min_items_required: 7

analysis_task:
  description: >
    Receive raw news items. Remove items older than 30 days or off-topic.
    Remove duplicates. Confirm each key fact is supported by its source URL.
    STRICT SOURCE FILTER: Reject any URLs from streaming, social media, or forum sites.
    Only accept articles from established text-based news outlets. 
    Validate date format is ISO 8601. Return a clean structured list with citations preserved.
  expected_output: A clean numbered list of minimum 3 verified news items with headline, source URL, date, and summary.
  agent: analyst
  context: [search_task]
  config:
    max_age_days: 30
    min_items_required: 3
    blocked_sources:
      - "spotify.com"
      - "apple.com"
      - "youtube.com"
      - "reddit.com"
      - "tiktok.com"
    preferred_sources:
      - "variety.com"
      - "deadline.com"
      - "hollywoodreporter.com"
      - "ew.com"
      - "ign.com"
      - "collider.com"
    quality_checks:
      - no_duplicate_headlines
      - source_url_valid
      - source_is_trusted_news_outlet
      - date_format_iso8601
      - summary_present

writing_task:
  description: >
    Use verified facts to write a Markdown newsletter using this EXACT template:

    ---
    # 🎬 {topic} — {today_date}
    ## 📰 Top Story
    [Most important item — 2 paragraphs]
    ## 🎭 Casting Buzz
    [Casting/actor news — bullet points with source links]
    ## 💰 Box Office Tracker
    [Box office items — bullet points with numbers if available]
    ## 👀 One to Watch
    [Upcoming film worth tracking — 1 paragraph]
    ## 🔗 Sources
    [Numbered list of all source URLs]
    ---
    Do NOT invent any facts.
  expected_output: A complete publication-ready Markdown newsletter following the template.
  agent: writer
  context: [analysis_task]
  config:
    variables:
      topic: "Entertainment news topic from search_task"
      today_date: "Current date (YYYY-MM-DD)"
    required_sections: 5

review_task:
  description: >
    Review the newsletter draft. Check:
    1. All 5 sections present
    2. Every claim traceable to verified facts — remove anything unsupported
    3. Valid Markdown formatting (no syntax errors)
    4. Friendly and professional tone
    5. Today's date in the title (YYYY-MM-DD format)
    Output the final clean newsletter ONLY — no commentary.
  expected_output: The final corrected publication-ready Markdown newsletter. Nothing else.
  agent: reviewer
  context: [writing_task]
  config:
    quality_gates:
      sections_present: 5
      max_editorial_issues: 1
      max_markdown_errors: 0
      max_unsupported_claims: 0

publish_task:
  description: >
    Prepare the reviewed newsletter for distribution:
    1. Add publication metadata (date, version, author tag)
    2. Validate all source URLs are accessible (return 200 status)
    3. Generate a plain-text version
    4. Save to timestamped file: newsletters/{YYYY-MM-DD}_{topic_slug}.md
    5. Log publication event with URL
  expected_output: Publication confirmation with file path, timestamp, and distribution status.
  agent: publisher
  context: [review_task]
  config:
    output_dir: "newsletters"
    file_format: "{YYYY-MM-DD}_{topic_slug}.md"
    validate_urls: true
    generate_plaintext: true
    optional: true
