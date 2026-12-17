# Bug log – agent_utils.py

| # | Function | What goes wrong | Cause in the code | Fix | How I found it |
|---|---|---|---|---|---|
| 1 | parse_tool_call | Nested arguments JSON is cut off and raises a decode error | First closing brace was selected instead of matching the whole JSON object | Used JSONDecoder.raw_decode from the first opening brace | Nested `arguments` test |
| 2 | trim_history | System instructions can be dropped | Returned only the newest slice | Preserve messages[0] and fill remaining capacity with newest messages | History length and system-retention test |
| 3 | should_stop | Missing key raises KeyError; max step boundary is off by one | Direct indexing and `>` comparison | Use `.get()` and stop at `>=` | Missing-key and boundary tests |
| 4 | is_repeated_call | Different arguments to the same tool are treated as a loop | Compared only tool name | Compare name and arguments | Same-name/different-arguments test |
| 5 | estimate_tokens | Under-counts non-multiples of four | Used floor division | Use ceiling division `(n + 3) // 4` | Five-character input test |
| 6 | redact_phone | Starter implementation already masks the specified 10-digit format correctly | No defect reproduced against the stated requirement | Retained the correct implementation and added a regression test | Checked 9876543210 -> XXXXXX3210 |
