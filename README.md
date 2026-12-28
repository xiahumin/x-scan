# x-scan

Daily tracker for AI lab accounts on X (OpenAI, Anthropic, Google DeepMind, SpaceXAI, DeepSeek).

- `x_scan.py` fetches public account data, zero dependencies
- GitHub Actions runs it every day at 07:00 Beijing time
- Results are committed to `data/` as dated JSON snapshots

Built to feed a Chinese AI-news content workflow: spot what the labs shipped today, then explain it in plain language for everyday readers. Next step is adding Grok for summarization and trend detection over the daily snapshots.
