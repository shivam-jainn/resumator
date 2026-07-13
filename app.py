import argparse
from pathlib import Path

from cache_store import build_bullet_cache, cache_needs_rebuild
from resume_pipeline import build_resume, tailor


def ensure_cache():
    if cache_needs_rebuild():
        build_bullet_cache()


def in_streamlit_runtime() -> bool:
    try:
        from streamlit.runtime.scriptrunner import get_script_run_ctx

        return get_script_run_ctx() is not None
    except Exception:
        return False


def render_streamlit_app():
    import streamlit as st

    st.set_page_config(page_title="Resumator", layout="wide")
    st.title("Resumator")
    st.caption("Paste a job description, generate a tailored resume variant, and copy the LaTeX.")
    jd_text = st.text_area(
        "Job Description",
        height=360,
        placeholder="Paste the job description here...",
    )
    output_name = st.text_input("Output name", value="streamlit_tailored")

    if st.button("Generate"):
        if not jd_text.strip():
            st.error("Paste a job description first.")
            return
        ensure_cache()
        variant_path = tailor(jd_text, output_name=output_name)
        tex_path = build_resume(variant_path)
        st.success(f"Generated {tex_path}")
        tex_output = Path(tex_path).read_text(encoding="utf-8")
        st.download_button("Download .tex", tex_output, file_name=Path(tex_path).name, mime="text/x-tex")
        st.text_area("Copyable .tex output", value=tex_output, height=500)


def main():
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="cmd")
    sub.add_parser("cache")
    tailor_cmd = sub.add_parser("tailor")
    tailor_cmd.add_argument("jd")
    tailor_cmd.add_argument("--output", default="tailored")
    gen_cmd = sub.add_parser("gen")
    gen_cmd.add_argument("variant")
    args, unknown = parser.parse_known_args()

    if args.cmd == "cache":
        build_bullet_cache()
        return
    if args.cmd == "tailor":
        ensure_cache()
        print(tailor(Path(args.jd).read_text(encoding="utf-8"), args.output))
        return
    if args.cmd == "gen":
        print(build_resume(args.variant))
        return
    if in_streamlit_runtime() or unknown:
        render_streamlit_app()
        return
    parser.print_help()


if __name__ == "__main__":
    main()
