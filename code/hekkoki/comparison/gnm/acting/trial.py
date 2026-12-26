"""Single text-only inference per target. Keep provider logs outside the repository."""

import os, subprocess, json, hashlib, tempfile, time, datetime, pathlib, sys

P = pathlib.Path
prompt = P("prompt.txt").read_bytes()
cache = P(os.environ["D"])
env = {
    k: v
    for k, v in os.environ.items()
    if not k.startswith(
        ("ANTHROPIC", "OPENAI", "GEMINI", "GOOGLE", "CLAUDE", "CODEX", "PYTHONPATH")
    )
}
for model in sys.argv[1:]:
    dest = cache / model
    dest.mkdir()
    work = tempfile.mkdtemp()
    tool = "claude" if model.startswith("claude") else "codex"
    if tool == "claude":
        cmd = [
            "claude",
            "-p",
            "--no-session-persistence",
            "--tools",
            "",
            "--strict-mcp-config",
            "--setting-sources",
            "",
            "--model",
            model,
            "--output-format",
            "json",
        ]
    else:
        cmd = [
            "codex",
            "exec",
            "--ignore-user-config",
            "--ignore-rules",
            "--ephemeral",
            "--skip-git-repo-check",
            "--no-subagents",
            "-s",
            "read-only",
            "-m",
            model,
            "-o",
            str(dest / "response"),
            "-",
        ]
    record = dict(
        model=model,
        version=subprocess.check_output(
            [tool, "--version"], env=env, cwd=work, text=True
        ).strip(),
        start=datetime.datetime.now().astimezone().isoformat(),
        prompt_sha256=hashlib.sha256(prompt).hexdigest(),
    )
    start = time.time()
    with (dest / "stdout").open("wb") as a, (dest / "stderr").open("wb") as b:
        try:
            record["code"] = subprocess.run(
                cmd, cwd=work, env=env, input=prompt, stdout=a, stderr=b, timeout=180
            ).returncode
        except subprocess.TimeoutExpired:
            record["code"] = "timeout"
    record["seconds"] = round(time.time() - start, 1)
    if tool == "claude" and record["code"] == 0:
        r = json.loads((dest / "stdout").read_text())
        record["used"] = list(r.get("modelUsage", {}))
        (dest / "response").write_text(r["result"])
    (dest / "record.json").write_text(json.dumps(record, indent=2))
    print(record, flush=True)
