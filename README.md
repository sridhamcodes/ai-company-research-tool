# AI Company Research Tool

Give it a list of web pages and it turns each one into a row in a spreadsheet: company, what they do, customers, industry, business model, key products, founded year and headquarters. It scrapes the page text, sends it to an AI model (Google Gemini), and saves the structured answer as a CSV.

## How it works

1. Reads URLs from `urls.txt`
2. Downloads each page and extracts the text (requests + BeautifulSoup)
3. Sends the text to Gemini and asks for the answer as JSON
4. Retries on server errors and skips pages that fail
5. Saves all results to a CSV file

## Setup

1. Install the libraries:
   ```
   pip install -r requirements.txt
   ```
2. Get a free API key from Google AI Studio and save it as an environment variable named `GEMINI_API_KEY`. On Windows:
   ```
   setx GEMINI_API_KEY "your-key-here"
   ```
   Then restart your terminal.
3. In `company_sheet.py`, replace the placeholder email in the `User-Agent` header with your own.

## Run

Put one URL per line in `urls.txt`, then run:

```
python company_sheet.py
```

## Notes

- Use it only on public pages, and check each site's robots.txt and terms first.
- Sites that load their content with JavaScript may return very little text, so the script prints the text length for each page as a sanity check.
- Only the first 8000 characters of each page are sent to the AI, to keep requests small. Facts that appear later on long pages can be missed.
- Some fields can come back blank. The AI is told to use only what the page text says for facts like the founding year and headquarters, so if the page text doesn't include them, the field stays empty instead of guessed. Summary fields like business model are short summaries and can be thin, so spot-check a few rows before relying on them.
- The free Gemini tier is rate-limited, and Google may use free-tier requests to improve its products, so don't send private data.
- Model names change over time. If you get a "model not found" error, update the model name in the script.