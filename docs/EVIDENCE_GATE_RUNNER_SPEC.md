# Evidence Gate Runner Spec

Evidence Gate Runner runs one gate command and writes:

- `<gate>.log`
- `<gate>.exitcode`
- `<gate>.result.json`
- `<gate>.summary.md`

All JSON is UTF-8. Logs strip trailing whitespace and summaries retain head/tail slices.
