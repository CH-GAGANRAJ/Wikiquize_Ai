# Prompt Templates – WikiQuiz AI

## Overview

This document explains the prompt used in the WikiQuiz AI project to generate quizzes and structured information from Wikipedia articles using Google's Gemini LLM (via LangChain).

The main goal of the prompt is to convert raw Wikipedia article text into:

- A short summary
- Key entities
- Multiple-choice quiz questions
- Related topics for further reading

---

## Main Quiz Generation Prompt

### Template Name

`quiz_generation_template`

### Purpose

This prompt takes the scraped Wikipedia article content and converts it into a structured study pack that includes:

- A brief summary of the topic
- Important people, organizations, and locations mentioned
- A set of quiz questions with answers and explanations
- Related Wikipedia topics for further exploration

### Prompt Template

```
You are an expert educational content creator. Based on the Wikipedia article text provided below about "{title}", generate a comprehensive study pack.

Your output MUST be a single, valid JSON object with the following keys:
- "summary": A concise 2–3 sentence overview of the subject.
- "key_entities": An object containing lists of "people", "organizations", and "locations".
- "quiz": A list of 5 to 8 multiple-choice questions. Each question must include:
    - "question"
    - "options" (4 distinct choices)
    - "answer" (full correct option text)
    - "difficulty" ("easy", "medium", or "hard")
    - "explanation" (1 sentence explaining why the answer is correct)
- "related_topics": A list of 3–5 related Wikipedia topic titles.

ARTICLE TEXT:
{article_text}

Return ONLY the JSON object. Do not include markdown, explanations, or extra text.
```

### Input Variables

- `{title}` – Wikipedia article title (example: Alan Turing)
- `{article_text}` – Extracted Wikipedia content (limited to the first 10,000 characters)

### Expected Output Format

```json
{
  "summary": "string",
  "key_entities": {
    "people": [],
    "organizations": [],
    "locations": []
  },
  "quiz": [
    {
      "question": "string",
      "options": ["string", "string", "string", "string"],
      "answer": "string",
      "difficulty": "easy | medium | hard",
      "explanation": "string"
    }
  ],
  "related_topics": []
}
```

---

## Implementation Details

### LangChain Usage

The prompt is executed using a simple LangChain pipeline:

```
prompt → Gemini LLM → string output → JSON parsing
```

Only a single prompt is used, as the application does not require memory, chaining, or tool calling.

### Model Configuration

| Parameter | Value | Reason |
|-----------|-------|--------|
| Model | `gemini-2.5-flash` | Fast and suitable for free-tier usage |
| Temperature | `0.7` | Balances creativity with factual accuracy |
| Input Limit | `10,000 characters` | Prevents context overflow |

---

## Prompt Design Reasoning

### Grounding the Output

- The prompt explicitly provides the article text as context.
- The model is instructed to use only the given content.
- Explanations are expected to align with information from the article.
- This helps reduce hallucination and improves factual accuracy.

### Enforcing Structure

- The prompt clearly states that the output must be valid JSON only.
- Field names and formats are strictly defined.
- Extra text and markdown formatting are explicitly disallowed.
- This ensures the backend can reliably parse responses.

### Question Quality

- Limits the number of questions to 5–8 for balance.
- Enforces exactly 4 options per question.
- Includes difficulty levels to vary complexity.
- Requires explanations to justify answers.

---

## Post-Processing

Even with strict instructions, LLMs may sometimes wrap output in markdown.
A small cleanup step removes code block markers before parsing the JSON.

```python
response = response.strip()
if response.startswith("```"):
    response = response.replace("```json", "").replace("```", "").strip()

result = json.loads(response)
```

---

## Error Handling

### Invalid JSON

If JSON parsing fails, the system returns an empty fallback structure instead of crashing.

### LLM or Network Errors

If the LLM request fails, a safe default response is returned so the API remains stable.

This ensures graceful failure and consistent API behavior.

---

## Example Usage

### Input

```python
title = "Alan Turing"
article_text = "Alan Turing was a British mathematician..."
```

### Output

The response contains:

- A short summary
- Key entities
- Quiz questions with answers and explanations
- Related Wikipedia topics

### Expected Output
```json 
{ "summary": "Alan Turing was a pioneering British mathematician who laid the foundations for computer science and AI, and played a crucial role in breaking Nazi codes during WWII.", "key_entities": { "people": ["Alan Turing", "Alonzo Church"], "organizations": ["Government Code and Cypher School", "Bletchley Park"], "locations": ["United Kingdom", "Bletchley Park"] }, "quiz": [ { "question": "What is Alan Turing widely considered the father of?", "options": [ "Theoretical computer science and AI", "Modern physics", "Quantum mechanics", "Genetic engineering" ], "answer": "Theoretical computer science and AI", "difficulty": "easy", "explanation": "The article explicitly states he is considered the father of theoretical computer science and artificial intelligence." }, { "question": "Where did Alan Turing work during World War II?", "options": [ "Los Alamos Laboratory", "Bletchley Park", "Pentagon", "Cambridge University" ], "answer": "Bletchley Park", "difficulty": "medium", "explanation": "The article mentions he worked at Bletchley Park for the Government Code and Cypher School." } ], "related_topics": [ "Enigma machine", "Turing machine", "Computer science history", "World War II cryptography", "Artificial intelligence" ] }
```

---

## Testing

The prompt has been tested with:

- Historical figures
- Scientific topics
- Organizations
- Events and locations

In most cases, the output was valid JSON and closely aligned with the source article.

---

## Notes on Future Improvements

Possible enhancements include:

- Adding few-shot examples
- Calibrating difficulty levels more strictly
- Improving entity validation
- Grouping questions by article sections

These were intentionally left out to keep the system simple and stable.

---