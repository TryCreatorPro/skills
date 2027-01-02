# Add a skill

1. Create `<skill-name>/` at the repository root using a short lowercase name with hyphens. Copy the structure of [realistic-b-roll](realistic-b-roll/).
2. Write `SKILL.md` for the agent. Include YAML frontmatter with a matching `name` and a `description` explaining when to use it. Keep runtime scripts and resources inside the skill folder.
3. Add a video you can share publicly to `examples/<skill-name>/` and include a small preview of the actual result. Keeping demos outside the skill avoids installing media with it.
4. Copy [the README template](templates/skill-readme.md) to the skill folder and replace every placeholder. Include any API costs, dependencies, or uploads. Keep promotion in the README only.
5. Add a row to the [root catalog](README.md#skills). Run `npx skills add . --list` at the repository root. Test the skill in a fresh project with the example prompt and verify the media links before opening a pull request.

Use local processing by default whenever it can do the job. Otherwise default to fal. Keep the README, agent instructions, starter prompts and CLI defaults aligned. Use one provider throughout an example. Document supported alternatives separately, in the order fal, Kie, PoYo, and switch only on request.

Keep credentials, private recordings, and customer data out of the repository.
