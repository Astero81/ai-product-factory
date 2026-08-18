# ImageGen Policy for Product Factory

## Default path

Use Codex `$imagegen` built-in image generation by default.

Image generation is appropriate here for:
- visual directions;
- Style Guide boards;
- UI Kit concept boards;
- key-screen mockups;
- product visuals/assets.

## Built-in vs API fallback

Built-in ImageGen is preferred and does not require `OPENAI_API_KEY`.

If the built-in image-generation tool is unavailable or fails:
- report `VISUAL_GENERATION_UNAVAILABLE`;
- do not silently move to the API/CLI path;
- ask the user whether to use API fallback.

API/CLI fallback requires explicit user approval and `OPENAI_API_KEY`.

## Project artifact handling

Preview-only images may remain in the system-generated location.

Images used by the project decision/implementation process must be copied into the repository, for example:

```text
.product-factory/design/visual-rounds/round-01/direction-a/style-guide.png
```

Do not overwrite existing variants. Version them.

## Prompt discipline

Use concise visual prompts with:
- purpose/audience;
- UI/product type;
- composition;
- visual character;
- hierarchy;
- important colors/materials/lighting if relevant;
- constraints/avoid list;
- exact short text only when necessary.

For iterative edits, state both:
- what must change;
- what must remain invariant.

## Typography caveat

Generated design boards can contain concise labels, but dense copy and production-critical typography require review. The actual design system should use real HTML/CSS/font assets, not rasterized board text.

## Authority

Generated imagery is conceptual evidence, not a source of exact numerical design tokens.
The Design System Agent normalizes the selected concept into implementable tokens and components.
