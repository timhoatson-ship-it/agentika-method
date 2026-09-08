# Selected sources checked on 8 September 2026

The operating model is a recommendation, not a benchmark-proven optimal pipeline.
These sources support particular capabilities or trade-offs. Recheck current
product documentation before implementing adapters or authentication.

## Research and engineering evidence

Understanding Agent Scaling in LLM-Based Multi-Agent Systems via Diversity
(February 2026). Its experiments concern reasoning/knowledge benchmarks, not
proof of the exact proposed production-software pipeline.
`https://arxiv.org/html/2602.03794v1`

Towards a Science of Scaling Agent Systems (April 2026 revision). Benefits vary
by task and coordination structure; its software subsets are small.
`https://arxiv.org/html/2512.08296v3`

Bias in the Loop: Auditing LLM-as-a-Judge for Software Engineering (2026 preprint).
`https://arxiv.org/html/2604.16790v1`

Anthropic: Harness design for long-running application development.
`https://www.anthropic.com/engineering/harness-design-long-running-apps`

Anthropic: Demystifying evals for AI agents.
`https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents`

OpenAI: Harness engineering: leveraging Codex in an agent-first world.
`https://openai.com/index/harness-engineering/`

## Current native tools

Official Codex plugin for Claude Code: delegation, reviews, local auth and the
app-server integration. Its optional stop-review hook is not the proposed
complete evidence gate and can create costly repeated loops.
`https://github.com/openai/codex-plugin-cc/blob/main/README.md`

Codex MCP-server deprecation notice and supported replacement.
`https://learn.chatgpt.com/docs/mcp-server`

Codex non-interactive execution, events and structured output.
`https://learn.chatgpt.com/docs/non-interactive-mode`

Claude Code programmatic execution.
`https://code.claude.com/docs/en/headless`

Claude Code memory / importing AGENTS.md.
`https://code.claude.com/docs/en/memory`

Claude Code authentication and credential-use policy.
`https://code.claude.com/docs/en/legal-and-compliance`

Grok Build overview, headless execution and native interfaces.
`https://docs.x.ai/build/overview`

## Evidence and controls

GitHub protected branches, required checks and allowed check sources.
`https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches`

GitHub secure use reference.
`https://docs.github.com/en/actions/reference/security/secure-use`

GitHub artifact attestations: provenance is not a security guarantee.
`https://docs.github.com/en/actions/concepts/security/artifact-attestations`

Playwright test isolation and best practices.
`https://playwright.dev/docs/best-practices`

Playwright screenshots, video and trace configuration.
`https://playwright.dev/docs/test-use-options`
