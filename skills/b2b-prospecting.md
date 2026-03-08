---
name: b2b-prospecting
description: B2B sales prospecting workflow - search leads, enrich contacts, and build prospect lists using Apollo Lead Scraper API.
---

# B2B Prospecting Skill

Comprehensive B2B prospecting workflow powered by the Apollo Lead Scraper API.

## What This Skill Does

- Searches for B2B leads matching specific criteria
- Enriches known emails with full contact profiles
- Profiles companies by industry, size, and location
- Builds structured prospect lists for sales teams

## Endpoints Used

### Search Leads
```
POST /api/search
Body: { "query": "CEO fintech New York", "limit": 10 }
```

### Search People
```
POST /api/people
Body: { "title": "CTO", "company": "Stripe", "location": "San Francisco", "limit": 10 }
```

### Search Companies
```
POST /api/companies
Body: { "query": "SaaS", "location": "United States", "employeeRanges": ["1,50"], "limit": 10 }
```

### Enrich Email
```
GET /api/enrich?email=john@company.com
```

## Response Schema

Each lead contains:
- `name` - Full name
- `email` - Business email
- `title` - Job title
- `company` - Company name
- `location` - City, State
- `phone` - Direct phone number
- `linkedin` - LinkedIn profile URL
- `industry` - Company industry
- `companySize` - Employee count
- `seniority` - Seniority level

## Subscribe

Get your API key at [RapidAPI](https://rapidapi.com/donnydev/api/apollo-lead-scraper)
