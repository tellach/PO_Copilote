"""
Demo scenarios for PO Copilot — ready-to-use examples for the presentation.
"""

DEMO_FEEDBACKS = {
    "enterprise_client": """
Client: Accenture (Enterprise Plan - €48k/year)
Source: Customer Success call notes + Support ticket #4521

"We've been using PlanFlow for 8 months now and overall satisfaction is good. 
However, we're hitting two critical blockers that are affecting our renewal decision:

1. No audit trail: Our compliance and security team requires a full log of who 
modified what and when in every project. Without this, we can't pass our SOC2 audit 
next quarter. This is a hard requirement.

2. Task multi-assignee: We run cross-functional projects with 5-10 people per task. 
Currently we can only assign one owner, which means we lose accountability visibility. 
We've created a workaround with tags but it's messy.

Everything else (Gantt view, integrations, reporting) is great. If these two issues 
are resolved by Q3, we will definitely renew and likely expand to 200 seats."
""",
    "smb_client": """
Client: GrowthLab (Startup Plan - €299/month)
Source: In-app feedback widget

"Love PlanFlow! Using it daily. A few things that would make it 10x better:
- Dark mode PLEASE 🙏 my eyes hurt after 8 hours
- The mobile app is slow when loading projects with lots of tasks
- Would be great to see burndown charts without having to export to Excel
- Maybe AI suggestions for task assignment? Like based on workload"
""",
    "power_user": """
Client: Marie Chen, Project Manager at DataStream
Source: Email to support@planflow.com

Hi,

I've been a PlanFlow power user for 2 years. Here's my honest feedback after the 
latest update:

GOOD: The new board view is excellent. Really improved my daily workflow.

NEEDS IMPROVEMENT:
- Recurring tasks: I set up 20+ recurring tasks every week manually. 
  Automation would save me 2 hours every Monday.
- The search is too basic. I can't filter by assignee + date range + tag at the same time.
- Slack notifications: I get 50+ notifications a day, most of them not relevant. 
  Need better filtering options.

I've recommended PlanFlow to 3 other companies. Happy to do a user interview if helpful.

Marie
"""
}

DEMO_FEATURES = [
    "Audit log & activity trail",
    "Multi-assignee tasks",
    "Recurring tasks automation",
    "Advanced search with multi-filter",
    "Burndown charts (native)",
    "Dark mode",
    "Slack notification settings",
    "AI-powered task assignment",
]

DEMO_STORY_REQUEST = """
Feature: Audit Log & Activity Trail

Enterprise clients need a complete, tamper-proof log of all actions taken in a project:
- Who created, modified, or deleted tasks, milestones, or documents
- Timestamp and user identity for each action
- Ability to filter by date range, user, project, and action type
- Export to CSV for compliance reporting
- Must meet SOC2 Type II requirements

Context: 40% of enterprise clients have requested this. It's blocking 3 renewal deals.
"""

if __name__ == "__main__":
    print("Demo data loaded successfully.")
    print(f"Available feedback scenarios: {list(DEMO_FEEDBACKS.keys())}")
    print(f"Available features to prioritize: {len(DEMO_FEATURES)}")
