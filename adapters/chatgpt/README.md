# ChatGPT adapter status

ClauseMap uses the same canonical `skills/clausemap/` workflow in ChatGPT surfaces that
support standalone or packaged Agent Skills and provide access to the local repository
commands. ChatGPT and Codex are not treated as one execution surface.

The skill format is compatible, but a local CLI cannot be assumed to exist in every
ChatGPT session. Until this repository's complete fixture is run in a supported
ChatGPT environment, ChatGPT runtime parity remains untested. V1 does not add a hosted
API or MCP server merely to remove that limitation.
