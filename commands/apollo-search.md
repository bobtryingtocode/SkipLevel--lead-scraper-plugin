---
name: apollo-search
description: Search for B2B leads using the Apollo Lead Scraper API. Find contacts by title, company, location, or industry.
---

# Apollo Lead Search

Search for B2B leads and contacts using the Apollo Lead Scraper API.

## Usage

```
/apollo-search <query>
```

## Examples

- `/apollo-search CEO software company New York`
- `/apollo-search CTO at Stripe`
- `/apollo-search VP Marketing fintech San Francisco`

## How it works

1. Takes your search query and calls the Apollo Lead Scraper API
2. Returns matching leads with: name, email, title, company, phone, LinkedIn
3. Results are formatted as a table for easy scanning

## API Call

```bash
curl -X POST https://apollo-lead-scraper.p.rapidapi.com/api/search \
  -H "X-RapidAPI-Key: YOUR_KEY" \
  -H "Content-Type: application/json" \
  -d '{"query": "CEO software company New York", "limit": 10}'
```

## Response Fields

| Field | Description |
|-------|-------------|
| name | Full name of the contact |
| email | Business email address |
| title | Job title |
| company | Company name |
| location | City, State |
| phone | Direct phone number |
| linkedin | LinkedIn profile URL |
| industry | Company industry |
| companySize | Number of employees |

## Subscribe

Get your API key at [RapidAPI](https://rapidapi.com/donnydev/api/apollo-lead-scraper)
