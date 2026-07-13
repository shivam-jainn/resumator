# Resumator

Tailor a resume from a job description and render a copyable LaTeX output.

## What this repo does

- Scans your bullet database from `data/jobs/` and `data/projects/`
- Builds a cache of bullet metadata in `cache/`
- Parses a JD and selects a tailored set of bullets
- Renders a `.tex` resume from a YAML variant
- Provides a Streamlit UI for pasting a JD and copying the output

## Main entrypoint

Use `app.py` for everything.

### Streamlit UI

```bash
streamlit run app.py
```

Paste a JD, click generate, then copy or download the LaTeX output.

### CLI

Rebuild the cache:

```bash
python app.py cache
```

Generate a variant YAML from a JD file:

```bash
python app.py tailor jd.txt --output my_variant
```

Render LaTeX from a variant YAML:

```bash
python app.py gen variants/my_variant.yml
```

## Project layout

- `app.py` - single entrypoint for CLI and Streamlit
- `resume_pipeline.py` - JD parsing, bullet ranking, variant generation, LaTeX rendering
- `cache_store.py` - cache build and hash tracking
- `resume_data.py` - shared YAML/data loading helpers
- `llm.py` - OpenAI client wrapper for local LM Studio
- `constants.py` - shared paths and model settings
- `config/` - archetype and skill configuration
- `data/` - source resume content
- `variants/` - generated variant YAML files
- `generated/` - generated `.tex` files

## Requirements

- Python 3.11+
- Local LM Studio running at `http://localhost:1234/v1`

Install Python dependencies:

```bash
pip install -r requirements.txt
```

## Notes

- The app assumes your OpenAI-compatible local server is available.
- If the cache is stale, the app rebuilds it automatically before tailoring.
