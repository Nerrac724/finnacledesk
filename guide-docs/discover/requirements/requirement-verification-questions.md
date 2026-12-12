# Requirement Verification Questions

## Question 1: Rule text boundaries
When extracting each rule's text, should I include the rule's heading line (`### **FIN-001 Meals**`) in the `text` field, or only the paragraph that follows?

**Options:**
- A. Include the heading in the `text` field
- B. Only the paragraph after the heading (recommended)
- C. Strip all markdown formatting from the text
- D. Other (please describe)

**Why I recommend B:** The `full_content` field already combines `rule_id`, `title` and `text`, so the heading would be duplicated. The test checks that FIN-003 doesn't appear in FIN-001's text, which suggests text holds only the paragraph.

[Answer]: B

---

## Question 2: Whitespace handling in rule text
The handbook has quoted list items (lines starting with `> `). Should I preserve these markdown quote markers in the `text` field, or strip them?

**Options:**
- A. Keep the `> ` prefix as-is
- B. Strip the `> ` prefix but keep the list structure (recommended)
- C. Remove all formatting, flatten to plain text
- D. Other (please describe)

**Why I recommend B:** The `clean_markdown()` function removes quote prefixes before lists in its regex, so the cleaned text won't have them. This keeps the text readable.

[Answer]: B

---

## Question 3: Score clamping
The score is `1 - cosine_distance`. If Chroma returns a negative distance (which shouldn't happen with cosine, but edge cases exist), should I clamp the score to [0, 1]?

**Options:**
- A. Yes, use `max(0, min(1, 1 - distance))` (recommended)
- B. No, trust Chroma's distance is always valid
- C. Raise an error if the score is out of range
- D. Other (please describe)

**Why I recommend A:** The requirement says "score from 0 to 1", so clamping ensures we meet that even if Chroma has floating-point quirks.

[Answer]: A

---

## Question 4: Rule ID extraction order
When extracting rule IDs from the reply, if a rule ID appears multiple times (e.g., "FIN-001 says X. Also see FIN-003 and FIN-001 again"), should I keep it only once at its first position?

**Options:**
- A. Keep each ID once, at its first appearance (recommended)
- B. Keep each ID once, at its last appearance
- C. Keep all occurrences as a list with duplicates
- D. Other (please describe)

**Why I recommend A:** The requirement says "in the order the reply first names them", which means first occurrence, no duplicates.

[Answer]: A

---

## Question 5: Passage count in search results
The constant `TOP_K = 5` is set, but the test checks `len(passages) <= handbook_search.TOP_K`. Should `search()` always return exactly 5 passages, or up to 5 (fewer if the handbook has fewer rules)?

**Options:**
- A. Always return exactly TOP_K passages (5)
- B. Return up to TOP_K passages (fewer if fewer rules exist) (recommended)
- C. Return all matches above a minimum score threshold
- D. Other (please describe)

**Why I recommend B:** The test uses `<=` not `==`, and in a small index (like the 4-rule fake index), there may not be 5 rules to return.

[Answer]: B

---

## Question 6: Case sensitivity in rule ID matching
When extracting rule IDs from the reply, should the regex be case-sensitive (only uppercase like `FIN-001`), or should it also match lowercase variants like `fin-001`?

**Options:**
- A. Case-sensitive: only uppercase `[A-Z]+-\d{3}` (recommended)
- B. Case-insensitive: match `fin-001` and normalize to `FIN-001`
- C. Accept both but keep the reply's original case
- D. Other (please describe)

**Why I recommend A:** The handbook uses only uppercase IDs, the given `RULE_ID` pattern in `handbook_search.py` is `r"\b[A-Z]+-\d{3}\b"`, and Gemini is instructed to cite uppercase IDs.

[Answer]: A

---

## Assumptions

Based on the code and tests, I'm assuming:

1. **The handbook format is stable:** Each rule has a heading `### **RULE-ID Title**`, and the text runs until the next `###` heading.

2. **Chroma query returns all requested fields:** The collection stores metadata with `rule_id`, `title`, `text`, and `source`, and `query()` returns them.

3. **Embedding dimensions match:** Gemini's embedding-2 model returns vectors of a fixed dimension, and Chroma stores them without issue.

4. **No empty rules:** Every rule has at least some text; we won't encounter a heading with no content.

5. **Full_content format:** The `full_content` field is exactly `f"{rule_id} {title}\n\n{text}"` as the docstring shows.

6. **The reply is plain text:** Gemini returns a string reply, not markdown or structured data, so rule IDs are extracted with a simple regex.

If any assumption is wrong, please let me know in your answers.
