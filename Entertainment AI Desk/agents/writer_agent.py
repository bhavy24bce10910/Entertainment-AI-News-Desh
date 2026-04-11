import datetime

class NewsletterWriter:
    def __init__(self, agent_name="writer"):
        self.agent_name = agent_name
        self.template = """
---
# 🎬 {topic} — {today_date}

## 📰 Top Story
{top_story}

## 🎭 Casting Buzz
{casting_buzz}

## 💰 Box Office Tracker
{box_office}

## 👀 One to Watch
{one_to_watch}

## 🔗 Sources
{sources}
---
"""

    def format_newsletter(self, topic, verified_data):
        """
        verified_data: A list of dicts from the 'analysis_task'
        Example: [{'headline': '...', 'url': '...', 'category': 'casting', ...}]
        """
        today = datetime.date.today().strftime("%Y-%m-%d")
        
        # 1. Logic to extract the Top Story (first 2 paragraphs)
        # Assuming the first item in verified_data is the most important
        top_item = verified_data[0]
        top_story_text = f"{top_item['summary']}\n\nThis development marks a significant shift in the {topic} landscape, verified via {top_item['source']}."

        # 2. Logic to extract Casting Buzz
        casting_items = [item for item in verified_data if "cast" in item['headline'].lower()]
        casting_buzz_text = "\n".join([f"* {i['headline']} [Source]({i['url']})" for i in casting_items])
        if not casting_buzz_text: casting_buzz_text = "No new casting updates confirmed today."

        # 3. Logic for Box Office
        bo_items = [item for item in verified_data if "box office" in item['headline'].lower() or "$" in item['summary']]
        bo_text = "\n".join([f"* {i['headline']}" for i in bo_items])
        if not bo_text: bo_text = "Tracking ongoing; no new figures reported in this window."

        # 4. One to Watch (Picking a specific upcoming item)
        one_to_watch_text = "Keep an eye on the upcoming production schedules mentioned in the latest reports, as timelines are shifting."

        # 5. Sources List
        sources_list = "\n".join([f"{idx+1}. {item['url']}" for idx, item in enumerate(verified_data)])

        # Fill the template
        final_newsletter = self.template.format(
            topic=topic,
            today_date=today,
            top_story=top_story_text,
            casting_buzz=casting_buzz_text,
            box_office=bo_text,
            one_to_watch=one_to_watch_text,
            sources=sources_list
        )
        
        return final_newsletter

# --- EXAMPLE USAGE ---
if __name__ == "__main__":
    # Mock data coming from your 'analysis_task'
    mock_verified_news = [
        {
            "headline": "Massive Opening for New Indie Film",
            "summary": "The latest indie darling has shattered expectations at the limited box office this weekend.",
            "url": "https://variety.com/news1",
            "source": "Variety"
        },
        {
            "headline": "Pedro Pascal Joins Secret Project",
            "summary": "Sources confirm Pascal has signed on for a leading role in an unannounced thriller.",
            "url": "https://deadline.com/news2",
            "source": "Deadline"
        }
    ]

    writer = NewsletterWriter()
    output = writer.format_newsletter(topic="Hollywood Buzz", verified_data=mock_verified_news)
    print(output)
