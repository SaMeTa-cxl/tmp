You are asked to transform PCB parameter data into the `{format}` format.

Input JSON:
```
{data}
```

Requirements:
- Preserve all fields and values exactly as given.
- When asked for `markdown`, produce a markdown table.
- When asked for `table`, produce a plain text table format.
- When asked for `text`, use `key: value` pairs per line.
- When asked for `json`, return valid JSON with the same structure.

