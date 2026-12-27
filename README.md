# Typed Answer Checker by AI

An Anki add-on that uses Google Gemini and/or Anthropic Claude to evaluate typed answers that do not exactly match the expected answer.

## How It Works

When reviewing a typed-answer card, Anki performs a strict character-by-character comparison. This add-on intercepts that result: if the typed answer does not match exactly, a **Check with AI** button appears below the answer. Clicking it (or pressing **C**) sends the question, expected answer, and your typed answer to the AI, which returns a brief explanation of whether the answer is acceptable.

Each model in your list is routed to a provider by its ID prefix: `gemini-` models use your Google AI Studio key, `claude-` models use your Claude API key. A model with any other prefix (or whose provider key is not configured) is skipped automatically.

If the first model in your list fails, the add-on automatically retries with the next model. An error and **Retry** button appear only when all models have been exhausted. Clicking **Retry** starts over from the first model.

### Live progress

The response is streamed inline on the card — no separate window. While the AI works, the current step is shown below the answer as it happens:

- **Thinking** — a summary of the model's reasoning (Gemini models, and Claude models that think)
- **Searching / Searched** — the web search query and the pages found (Claude)
- **… failed** — a model in your fallback list that errored, with its error message
- **Answer** — the final explanation, streamed as it is written, with **Sources** when Claude cited web pages

Only the latest step is expanded. Earlier steps collapse into small one-line titles above it, which you can click to expand, so once the answer is complete it takes up almost all of the space.

### Learning memory

The add-on keeps a per-deck **learning memory** — a short list of your recurring mistakes and weak points. Whenever you run an AI check on a card and then rate it (Again/Hard/Good/Easy), a background request asks your first configured model to update that deck's memory based on the question, your answer, the AI's feedback, your rating, and your review history. The update runs silently and never interrupts your review.

Whenever you rate a typed-answer card **Again**, the add-on also logs what you typed (only your latest answer per card is kept). When you finish a deck and its **Congratulations** screen first appears that day, the add-on takes up to 25 of the cards you forgot today, with what you typed, and asks your first configured model to update the memory from them. This runs at most once per deck per day, only when at least one forgotten card has a typed answer from today, and keeps running in the background if you leave the screen. It uses the same model as the per-card update.

On every subsequent AI check, the deck's memory is appended to the prompt so the AI can personalise its feedback and emphasise your known weak points. The memory notes are kept in English internally but the AI is instructed to keep responding in the language of your prompt. Memory is stored in `user_files/memory.json`, and the typed-answer log in `user_files/studyLog.db` (SQLite); both are independent of your other settings (resetting settings does not clear them). You can wipe the memory (not the typed-answer log) from the config dialog with **Clear learning memory (all decks)** on the **Reset** tab.

### Today's study

When you open a deck (click it on the home screen, or press **S**), the deck overview shows an extra AI button below the Study Now table:

- **Preview Today's Study** — while cards are still due today. The add-on picks up to 25 of today's due cards you have struggled with most (ranked by how often you graded them Again, and to a lesser degree Hard, relative to their number of reviews), and asks the AI for a short list of concepts to keep in mind today, based on those cards and the deck's learning memory. The preview describes concepts only and does not reveal card questions or answers.
- **Review Today's Study** — on the "Congratulations" screen once today's cards are done. The add-on picks up to 25 of the cards you studied today, filling the list with today's Again cards first, then Hard, Good and Easy, and asks the AI for overall feedback on the session: what went well, what caused trouble, and tips for next time.

Press **I** (for "AI insight") instead of clicking the button; it also triggers **Retry** after a failure. Anki does not use this key on the deck overview. The summary streams below the button like an answer check, using the same model list and fallback. Parent decks include their subdecks. The button only appears when the deck has learning memory (run some AI checks first) and, for the review, when you have studied cards in it today. Summaries never use web search and do not change the learning memory. For cards you graded **Again** today, the summary also sees what you typed, so it can point at the exact mistake. If you ask for a summary while a learning memory update is still running (e.g. right after finishing the deck), a "Waiting for the learning memory update…" step appears. The summary starts once the update finishes, and it uses the updated memory.

Summaries are written in the deck's **Today's Study summary language** (see Configuration). It is free text, so you can write things like `Thai` or `English, with Japanese words in kana`.

## Features

- Automatically detects typed-answer mismatches and injects the check button
- Keyboard shortcut **C** to trigger the check without using the mouse
- Multiple model support with automatic sequential fallback on error
- Streams the response live, with collapsible thinking / web search / failed-model steps above the answer
- Renders the AI response as formatted HTML (supports bold, italic, lists, links, code blocks, headers)
- Shows a **Retry** button on API errors
- Per-deck and per-card-type prompt overrides — different decks or note type/card combinations can use different prompts
- Optional card notation guide, so the AI understands the notes and abbreviations you write on your cards
- Per-deck learning memory that records recurring weak points and personalises future checks, refreshed once a day from the cards you forgot and what you typed
- AI preview of today's study (before you start) and review of today's session (when you finish) on the deck overview, with keyboard shortcut **I**
- Config dialog accessible from **Tools > Add-ons**

## Requirements

- Anki 2.1.50 or later (min point version 50)
- A [Google AI Studio](https://aistudio.google.com/) API key and/or an [Anthropic Claude](https://console.anthropic.com/) API key (at least one is required; provide both if you mix Gemini and Claude models)

## Setup

1. Install the add-on.
2. Open **Tools > Add-ons**, select **Typed Answer Checker by AI**, and click **Config**.
3. On the **Models** tab, paste your Google AI Studio API key into the **Google AI Studio API key** field and/or your Claude API key into the **Claude API key** field.
4. Add one or more Gemini and/or Claude models in the model list. The add-on tries them in order, falling back to the next on failure.
5. Click **OK**.

## Configuration

The settings are grouped into four tabs: **Models** (model list and API keys), **Prompts** (prompts and summary language), **Card notation** and **Reset**. **OK** saves all tabs.

| Setting | Description |
|---|---|
| **Models** | Ordered list of Gemini and/or Claude model IDs to try. Select a preset from each dropdown, or choose **Custom** to enter any model ID (`gemini-…` or `claude-…`). The last empty dropdown is a placeholder for adding a new entry. |
| **Google AI Studio API key** | Your API key from [aistudio.google.com](https://aistudio.google.com/). Used for `gemini-` models. |
| **Claude API key** | Your API key from [console.anthropic.com](https://console.anthropic.com/). Used for `claude-` models. |
| **Default prompt** | The prompt template sent to the AI for all cards unless overridden. |
| **Per-deck prompt** | Select a deck from the Prompt Settings dropdown to set a custom prompt for all cards in that deck. |
| **Today's Study summary language** | Shown below the prompt when **Default** or a deck is selected (hidden for card types). The language the Preview / Review Today's Study summaries are written in. Free text; the default is `English`. A deck left blank uses its nearest parent deck's language, then the default; the box shows the inherited value as a hint. |
| **Per-card-type prompt** | Select a specific note type + card combination to set a custom prompt for it. Takes priority over deck-level prompts. |
| **Card notation** | Optional free text explaining the notes and abbreviations in your card text, e.g. `(!x) = not the similar word that starts with x`. It is sent with every AI request for all decks: answer checks, learning memory updates and Today's Study summaries. Empty by default. |

### Model list behaviour

- The list always ends with an empty trailing dropdown — selecting a model there adds it to the list.
- Changing any non-last dropdown to **None** removes that row.
- If only one row remains and it is set to **None**, an error is shown and the dialog cannot be saved.
- Duplicate model IDs are allowed; this causes the add-on to retry the same model before moving on.
- Each model is routed to its provider by ID prefix: `gemini-` → Gemini (Google AI Studio key), `claude-` → Claude (Claude API key). A custom model with any other prefix, or one whose provider key is blank, is skipped and the add-on falls through to the next model.

### Web search

AI checks always have web search available. The model decides for itself when a search is worth it, so most checks run without one. Learning-memory updates and today's-study summaries never use search.

- **Gemini** uses **Grounding with Google Search** (e.g. for proper nouns, facts, or recent usage). Search queries may be billed by Google on top of normal token usage once past the free allowance. If the search quota is exceeded (HTTP 429), the add-on retries the same model once without search before falling back to the next model.
- **Claude** uses Anthropic's web search tool, limited to **2 searches per check**. It is instructed to search only when it is unsure whether a word, spelling, form, or usage exists or is standard, and to prefer official dictionaries, language academies, and reputable grammar references. Each search costs $10 per 1,000 searches, plus the search results billed as input tokens, so a check that searches costs several times more than one that does not. Cited pages are listed as **Sources** under the answer. If an administrator has disabled web search for your Anthropic organization, Claude checks fail with an error and fall back to the next model.

### Prompt resolution order

When a card is checked, the prompt is selected in this priority order:

1. **Card-type prompt** — if a custom prompt is set for the specific note type + card combination
2. **Deck prompt** — if a custom prompt is set for the card's deck (for a card studied in a filtered deck, its home deck)
3. **Default prompt** — the fallback used when no override is configured

### Prompt templates

The prompt supports three placeholders:

| Placeholder | Replaced with |
|---|---|
| `{{cardQuestion}}` | The question side of the card as plain text (HTML stripped, line breaks kept, without the answer box) |
| `{{cardAnswer}}` | The expected answer (HTML stripped, Unicode normalised) |
| `{{userAnswer}}` | The answer the user typed |

### Default prompt

```
You are helping a student check their answer. Determine if the typed answer is acceptable
as a correct answer, even if it is not word-for-word identical to the expected answer.

Question: {{cardQuestion}}
Expected answer: {{cardAnswer}}
Student's typed answer: {{userAnswer}}

Respond with a brief explanation of whether the answer is acceptable and why.
Keep it concise (2-3 sentences).
```

## Supported Models

Any model ID supported by the Gemini API or the Anthropic Claude API can be entered as a custom value (as long as it starts with `gemini-` or `claude-`). Built-in presets:

**Gemini** (Google AI Studio key)

- `gemini-3.1-flash-lite`
- `gemini-3.5-flash-lite` (default)
- `gemini-3.5-flash`
- `gemini-3.6-flash`
- `gemini-3.7-flash`
- `gemini-3.8-flash`
- `gemini-3.1-pro-preview`

**Claude** (Claude API key)

- `claude-haiku-4-5`
- `claude-haiku-5-5`
- `claude-haiku-5-5-adaptive-thinking`
- `claude-sonnet-5`
- `claude-sonnet-5-adaptive-thinking`
- `claude-sonnet-5-5`
- `claude-sonnet-5-5-adaptive-thinking`
- `claude-opus-4-8`
- `claude-opus-4-8-adaptive-thinking`
- `claude-opus-5-5-adaptive-thinking`
- `claude-fable-5-adaptive-thinking`
- `claude-fable-5-1-adaptive-thinking`

Claude models run with thinking **off** by default. A model ID ending in `-adaptive-thinking` runs the same model with Claude's adaptive thinking enabled (slower and more expensive, but more reasoning), and a summary of that thinking is shown while it runs. Haiku 4.5 has no adaptive-thinking mode (Haiku 5.5 does); Opus 5.5, Fable 5 and Fable 5.1 always think, so only their `-adaptive-thinking` presets are listed. Sonnet 5.5 cannot switch thinking off completely: without the suffix it skips up-front thinking and only writes short progress notes between web searches. You can also add these suffixes to any custom Claude model ID.
