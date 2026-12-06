"""Streamlit web UI: type a topic, watch live progress, download the report.
Run:  streamlit run ui/app.py
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import streamlit as st

st.set_page_config(page_title="Multi-Agent Research System", page_icon="🤖", layout="wide")


@st.cache_resource
def get_orchestrator():
    # capture print() output of agents into the UI
    import io
    import contextlib
    from orchestrator import Orchestrator

    class TrackedOrchestrator:
        def __init__(self):
            self.inner = Orchestrator()
            self.lines = []

        def _log(self, text):
            for line in text.splitlines():
                if line.strip():
                    self.lines.append(line)

        def run(self, topic):
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                # monkey-patch print inside run by wrapping stdout per-line
                result = self.inner.run(topic)
            return result

    # simpler: patch builtins print during run
    import builtins

    class Orch:
        def __init__(self):
            self.inner = Orchestrator()
            self.lines = []

        def run(self, topic):
            real_print = builtins.print
            orch = self

            def print(*args, **kwargs):
                text = " ".join(str(a) for a in args)
                for line in text.splitlines():
                    if line.strip():
                        orch.lines.append(line)

            builtins.print = print
            try:
                return self.inner.run(topic)
            finally:
                builtins.print = real_print

    return Orch()


st.title("🤖 سیستم چندایجنتی پژوهش و گزارش‌نویسی")
st.caption("Planner → Researcher → Analyst → Writer → Reviewer  |  با حافظه و RAG")

col1, col2 = st.columns([3, 1])
with col1:
    topic = st.text_input("موضوع تحقیق:", value="Blockchain Technology")
with col2:
    st.write("")
    run_btn = st.button("🚀 شروع", use_container_width=True, type="primary")

if run_btn and topic:
    # input guardrail
    from guardrails.input_checks import check_topic
    check = check_topic(topic)
    if not check["ok"]:
        st.error(f"❌ ورودی رد شد: {check['reason']}")
        st.stop()

    orch = get_orchestrator()
    orch.lines = []

    status = st.empty()
    log_box = st.container()
    with log_box:
        st.subheader("📡 پیشرفت زنده")
        log_area = st.empty()

    import threading
    import time

    result_holder = {}

    def worker():
        try:
            result_holder["result"] = orch.run(topic)
        except Exception as e:
            result_holder["error"] = str(e)

    t = threading.Thread(target=worker, daemon=True)
    t.start()

    shown = 0
    while t.is_alive() or shown < len(orch.lines):
        if len(orch.lines) > shown:
            new = "\n".join(orch.lines[shown:])
            shown = len(orch.lines)
            log_area.code(new, language=None)
        time.sleep(0.5)

    t.join()
    log_area.code("\n".join(orch.lines[-40:]) or "(no output)", language=None)

    if "error" in result_holder:
        st.error(f"❌ خطا: {result_holder['error']}")
        st.stop()

    result = result_holder.get("result", {})
    content = result.get("content", "") if isinstance(result, dict) else getattr(result, "content", "")

    # output guardrail
    from guardrails.output_checks import check_report
    out = check_report(content)
    for w in out["warnings"]:
        st.warning(f"⚠️ {w}")

    st.success("✅ گزارش آماده شد")
    st.markdown(content)
    st.download_button("📥 دانلود گزارش (.md)", content, file_name="report.md",
                       mime="text/markdown")

elif run_btn:
    st.warning("موضوع را بنویس!")
