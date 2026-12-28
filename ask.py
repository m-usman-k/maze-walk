import shutil
import subprocess
import tempfile


def ask(model, prompt, effort="medium", timeout=420):
    """One question to a model through the Claude Code command line, with every tool off."""
    command = [shutil.which("claude") or "claude", "-p", "--model", model, "--effort", effort,
               "--tools", "", "--setting-sources", "", "--strict-mcp-config",
               "--no-session-persistence",
               "--system-prompt", "Answer the question from what you are given."]
    done = subprocess.run(command, input=prompt, capture_output=True, text=True,
                          encoding="utf-8", cwd=tempfile.gettempdir(), timeout=timeout)
    if done.returncode:
        raise RuntimeError((done.stderr or done.stdout)[-400:])
    return done.stdout
