# GenAI language rules

Edit [models.json](models.json) to add or change a model, its GitHub Linguist
languages, prompt extensions or card color. Use unique language names (no spaces),
unique extensions and a hex color. An empty extension list keeps an existing
language alias without adding file patterns. The GenAI card counts detected lines
for these models only; models with no detected lines are not shown.

A change on `main` regenerates [the shared Git attributes preset](prompt.gitattributes)
and the public GenAI card. The regular weekly card update stays enabled.

Git does not fetch remote attributes on its own. When a model's file patterns
change, copy the current preset into the project's marked prompt block, manually
run [the reusable sync workflow](../.github/workflows/sync-genai-attributes.yml), or run
`python /path/to/oseconds/genai/sync.py --target /path/to/project/.gitattributes`
with a current checkout of this repository. Commit the resulting project file so
GitHub Linguist can see it. Remove older copies of the prompt-language patterns
when opting in; leave the project's LFS and other attributes in place.

Example consumer workflow:

```yaml
name: Sync GenAI prompt attributes
on:
  workflow_dispatch:
permissions:
  contents: write
jobs:
  sync:
    uses: oseconds/oseconds/.github/workflows/sync-genai-attributes.yml@main
```

The sync job runs only on request and commits only if the marked block changed. Everything outside the
block stays in the project repository's control.
